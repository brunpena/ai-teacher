"""Processamento do material no worker (UC-22, RF-22, RNF-07).

`processar_material` é registrada em app/worker.py e enfileirada pelo
`MaterialService.confirmar`. Passos:

1. Marca "processando" (material que sumiu: termina sem erro).
2. Baixa do storage e grava o sha256 real do arquivo.
3. PDF: abre com PyMuPDF e extrai markdown por página com `pymupdf4llm`, que
   preserva títulos e blocos de código. Sem OCR (fora do MVP, RN-13).
   TXT e MD: o texto inteiro vira a página 1.
4. Divide em trechos de ~TAMANHO_TRECHO_TOKENS com SOBREPOSICAO_TRECHO_TOKENS,
   sem passar de uma página para outra (a fonte cita a página exata) e sem
   partir bloco de código quando ele cabe num trecho.
5. Gera os embeddings em lote e grava os trechos com o status "pronto".

Falha temporária (download, extração, embeddings) volta para a fila até
MAX_TENTATIVAS_PROCESSAMENTO novas tentativas; na última, "erro" com a
mensagem e nenhum trecho. Problema do próprio arquivo (páginas demais, sem
texto, PDF inválido) vira "erro" na hora: tentar de novo não muda o resultado.
"""

import asyncio
import hashlib
import json
import logging
import math
import re
import time
from dataclasses import dataclass
from typing import Any
from uuid import UUID

import pymupdf
import pymupdf4llm
from arq import Retry

from app.config import get_limits
from app.core.ai.embeddings import embed_texts
from app.core.storage import apagar_arquivo, baixar_arquivo
from app.database.session import definir_escola_ativa, get_sessionmaker
from app.modules.materiais.models import EMBEDDING_DIM
from app.modules.materiais.policies import MIMES_DE_TEXTO
from app.modules.materiais.service import MaterialService

logger = logging.getLogger("app.materiais")

MSG_SEM_TEXTO = "Não foi possível ler o texto deste arquivo."  # texto do UC-13
MSG_PDF_INVALIDO = "O arquivo não é um PDF válido ou está corrompido."
MSG_PDF_PROTEGIDO = "O PDF está protegido por senha. Envie uma versão sem senha."
MSG_FALHA_EXTRACAO = "Não foi possível extrair o texto do arquivo. Tente enviar de novo mais tarde."
MSG_FALHA_EMBEDDINGS = (
    "O serviço de IA não respondeu ao processar o arquivo. Tente enviar de novo mais tarde."
)

# Estimativa de tokens sem tokenizador (o tiktoken não está no projeto e o modelo de
# embeddings varia por provedor): ~4 caracteres por token, a média usual em texto
# em português e código. Serve para dimensionar os trechos, não para cobrança.
CARACTERES_POR_TOKEN = 4


class ArquivoInvalido(Exception):
    """Problema do próprio arquivo: vira "erro" sem nova tentativa."""


class FalhaTemporaria(Exception):
    """Falha que pode passar (storage, extração, provedor de embeddings): tenta de novo."""


# =====================================================================
# Tarefa
# =====================================================================


async def processar_material(ctx: dict[str, Any], escola_id: str, material_id: str) -> None:
    inicio = time.perf_counter()
    tentativa = int(ctx.get("job_try") or 1)
    limits = get_limits()
    mid = UUID(material_id)

    async with get_sessionmaker()() as db:
        await definir_escola_ativa(db, UUID(escola_id))
        service = MaterialService(db)

        material = await service.iniciar_processamento(mid)
        if material is None:
            logger.info("Material %s não existe mais ou saiu do tutor; processamento ignorado", material_id)
            return
        chave = material.storage_key

        try:
            dados = await _baixar(chave)
            sha256 = hashlib.sha256(dados).hexdigest()
            if material.mime in MIMES_DE_TEXTO:
                paginas_md, total_paginas = extrair_texto(dados)
            else:
                paginas_md, total_paginas = await asyncio.to_thread(
                    extrair_paginas, dados, limits.max_paginas_por_arquivo
                )
            trechos = dividir_em_trechos(
                paginas_md, limits.tamanho_trecho_tokens, limits.sobreposicao_trecho_tokens
            )
            vetores = await _gerar_embeddings([t.conteudo for t in trechos])
        except ArquivoInvalido as exc:
            await service.marcar_erro(mid, str(exc))
            _registrar(material_id, escola_id, "erro", inicio, erro=str(exc))
            return
        except FalhaTemporaria as exc:
            if not await service.material_existe(mid):
                await _apagar_sem_falhar(chave)
                return
            if not await service.material_no_tutor(mid):
                return  # desligado do tutor no meio (RN-18): o arquivo fica nas outras abas
            if tentativa <= limits.max_tentativas_processamento:
                logger.warning(
                    "Falha temporária ao processar o material %s (tentativa %s): %s",
                    material_id, tentativa, exc.__cause__ or exc,
                )
                raise Retry(defer=limits.espera_reprocessamento_segundos * tentativa) from exc
            await service.marcar_erro(mid, str(exc))
            _registrar(material_id, escola_id, "erro", inicio, erro=str(exc))
            return

        pronto = await service.concluir_processamento(
            mid,
            sha256=sha256,
            paginas=total_paginas,
            trechos=[
                {
                    "ordem": ordem,
                    "pagina": trecho.pagina,
                    "conteudo": trecho.conteudo,
                    "tokens": trecho.tokens,
                    "embedding": vetor,
                }
                for ordem, (trecho, vetor) in enumerate(zip(trechos, vetores, strict=True))
            ],
        )
        if not await service.material_existe(mid):
            # Removido durante o processamento: os trechos saíram com ele (cascata)
            await _apagar_sem_falhar(chave)
            logger.info("Material %s removido durante o processamento", material_id)
            return
        if pronto is None:
            # Desligado do tutor durante o processamento (RN-18): nenhum trecho gravado
            logger.info("Material %s saiu do tutor durante o processamento", material_id)
            return

        # RNF-07: tempo entre "pendente" (criação) e "pronto"
        espera = (pronto.processado_em - pronto.criado_em).total_seconds()
        _registrar(
            material_id, escola_id, "pronto", inicio,
            paginas=total_paginas, trechos=len(trechos), segundos_pendente_ate_pronto=round(espera, 3),
        )


async def _baixar(chave: str) -> bytes:
    try:
        return await baixar_arquivo(chave)
    except Exception as exc:
        raise FalhaTemporaria(MSG_FALHA_EXTRACAO) from exc


async def _gerar_embeddings(textos: list[str]) -> list[list[float]]:
    try:
        vetores = await embed_texts(textos)
    except Exception as exc:
        raise FalhaTemporaria(MSG_FALHA_EMBEDDINGS) from exc
    if len(vetores) != len(textos) or any(len(v) != EMBEDDING_DIM for v in vetores):
        raise FalhaTemporaria(MSG_FALHA_EMBEDDINGS)
    return vetores


async def _apagar_sem_falhar(chave: str) -> None:
    try:
        await apagar_arquivo(chave)
    except Exception:
        logger.exception("Não foi possível apagar o arquivo %s do storage", chave)


def _registrar(material_id: str, escola_id: str, status: str, inicio: float, **extra: Any) -> None:
    """Log JSON do processamento (RNF-07)."""
    logger.info(
        json.dumps(
            {
                "evento": f"material_{status}",
                "material_id": material_id,
                "escola_id": escola_id,
                "duracao_tarefa_s": round(time.perf_counter() - inicio, 3),
                **extra,
            },
            ensure_ascii=False,
        )
    )


# =====================================================================
# Extração (PyMuPDF + pymupdf4llm)
# =====================================================================


def extrair_paginas(dados: bytes, max_paginas: int) -> tuple[list[tuple[int, str]], int]:
    """Markdown de cada página com texto, numeradas a partir de 1, e o total de páginas.

    Levanta `ArquivoInvalido` para PDF inválido, protegido, com páginas demais
    ou sem texto (escaneado), e `FalhaTemporaria` se a extração quebrar no meio.
    """
    try:
        documento = pymupdf.open(stream=dados, filetype="pdf")
    except Exception as exc:
        raise ArquivoInvalido(MSG_PDF_INVALIDO) from exc
    with documento:
        if documento.needs_pass:
            raise ArquivoInvalido(MSG_PDF_PROTEGIDO)
        total = documento.page_count
        if total > max_paginas:
            raise ArquivoInvalido(
                f"O arquivo tem {total} páginas; o limite é {max_paginas} páginas por arquivo."
            )
        if total == 0:
            raise ArquivoInvalido(MSG_SEM_TEXTO)
        try:
            partes = pymupdf4llm.to_markdown(
                documento, page_chunks=True, use_ocr=False, show_progress=False
            )
        except Exception as exc:
            raise FalhaTemporaria(MSG_FALHA_EXTRACAO) from exc

    paginas = []
    for indice, parte in enumerate(partes):
        texto = (parte.get("text") or "").strip()
        if _tem_texto(texto):
            numero = (parte.get("metadata") or {}).get("page_number") or indice + 1
            paginas.append((int(numero), texto))
    if not paginas:
        raise ArquivoInvalido(MSG_SEM_TEXTO)
    return paginas, total


def extrair_texto(dados: bytes) -> tuple[list[tuple[int, str]], int]:
    """Arquivo de texto (TXT ou Markdown): o conteúdo inteiro é a página 1.

    Lê UTF-8 (com ou sem BOM) e, se não for, Windows-1252, comum em arquivos
    salvos pelo Bloco de Notas antigo. Sem texto: `ArquivoInvalido`.
    """
    try:
        texto = dados.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = dados.decode("cp1252", errors="replace")
    texto = texto.replace("\r\n", "\n").replace("\x00", "").strip()
    if not _tem_texto(texto):
        raise ArquivoInvalido(MSG_SEM_TEXTO)
    return [(1, texto)], 1


def _tem_texto(markdown: str) -> bool:
    """Ignora o que não é texto lido do arquivo (marcas de imagem, separadores)."""
    sem_imagens = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", markdown)
    return bool(re.search(r"\w", sem_imagens))


# =====================================================================
# Divisão em trechos (UC-22)
# =====================================================================


@dataclass(frozen=True)
class Trecho:
    pagina: int
    conteudo: str
    tokens: int


@dataclass(frozen=True)
class _Bloco:
    texto: str
    codigo: bool

    @property
    def tokens(self) -> int:
        return estimar_tokens(self.texto)

    @property
    def titulo(self) -> bool:
        return not self.codigo and "\n" not in self.texto and self.texto.startswith("#")


def estimar_tokens(texto: str) -> int:
    """Tokens aproximados: 1 token a cada CARACTERES_POR_TOKEN caracteres (arredonda para cima)."""
    return math.ceil(len(texto) / CARACTERES_POR_TOKEN)


def dividir_em_trechos(
    paginas: list[tuple[int, str]], tamanho_tokens: int, sobreposicao_tokens: int
) -> list[Trecho]:
    """Trechos de até `tamanho_tokens`, com `sobreposicao_tokens` repetidos do fim do anterior.

    Junta parágrafos e blocos inteiros da mesma página. Um bloco de código só é
    partido se sozinho passar do tamanho (cada pedaço continua com as cercas ```).
    Um título no fim de um trecho vai para o começo do próximo, junto do conteúdo dele.
    """
    sobreposicao_tokens = min(sobreposicao_tokens, tamanho_tokens // 2)
    trechos: list[Trecho] = []
    for numero, markdown in paginas:
        blocos = [
            pedaco
            for bloco in _blocos(markdown)
            for pedaco in _partir_bloco(bloco, tamanho_tokens)
        ]
        atual: list[_Bloco] = []
        novos = 0  # blocos do trecho atual que não vieram da sobreposição
        for bloco in blocos:
            if novos and _tokens(atual + [bloco]) > tamanho_tokens:
                proximo: list[_Bloco] = []
                if novos > 1 and atual[-1].titulo and _tokens([atual[-1], bloco]) <= tamanho_tokens:
                    proximo.append(atual.pop())
                trechos.append(_trecho(numero, atual))
                atual = _sobreposicao(atual, sobreposicao_tokens) + proximo
                if _tokens(atual + [bloco]) > tamanho_tokens:
                    atual = proximo
                novos = len(proximo)
            atual.append(bloco)
            novos += 1
        if novos:
            trechos.append(_trecho(numero, atual))
    return trechos


def _tokens(blocos: list[_Bloco]) -> int:
    return estimar_tokens(_juntar(blocos))


def _juntar(blocos: list[_Bloco]) -> str:
    return "\n\n".join(b.texto for b in blocos)


def _trecho(pagina: int, blocos: list[_Bloco]) -> Trecho:
    conteudo = _juntar(blocos)
    return Trecho(pagina=pagina, conteudo=conteudo, tokens=estimar_tokens(conteudo))


def _blocos(markdown: str) -> list[_Bloco]:
    """Parágrafos (separados por linha em branco) e blocos de código cercados por ```."""
    blocos: list[_Bloco] = []
    linhas: list[str] = []
    em_codigo = False

    def fechar_texto() -> None:
        texto = "\n".join(linhas).strip()
        if texto:
            blocos.append(_Bloco(texto, codigo=False))
        linhas.clear()

    for linha in markdown.splitlines():
        if linha.lstrip().startswith("```"):
            if em_codigo:
                linhas.append(linha)
                blocos.append(_Bloco("\n".join(linhas), codigo=True))
                linhas.clear()
                em_codigo = False
            else:
                fechar_texto()
                linhas.append(linha)
                em_codigo = True
        elif em_codigo:
            linhas.append(linha)
        elif not linha.strip():
            fechar_texto()
        else:
            linhas.append(linha)
    if em_codigo:  # cerca sem fechamento: fecha para o trecho continuar sendo markdown válido
        linhas.append("```")
        blocos.append(_Bloco("\n".join(linhas), codigo=True))
    else:
        fechar_texto()
    return blocos


def _partir_bloco(bloco: _Bloco, tamanho_tokens: int) -> list[_Bloco]:
    """Divide só o bloco que sozinho não cabe num trecho."""
    if bloco.tokens <= tamanho_tokens:
        return [bloco]
    limite = tamanho_tokens * CARACTERES_POR_TOKEN
    if not bloco.codigo:
        return [_Bloco(p, codigo=False) for p in _partir_texto(bloco.texto, limite)]

    linhas = bloco.texto.split("\n")
    abertura, corpo = linhas[0], linhas[1:-1]
    espaco = max(limite - len(abertura) - len("\n```") - 1, 1)
    pedacos: list[_Bloco] = []
    grupo: list[str] = []
    tamanho = 0
    for linha in (p for linha in corpo for p in _partir_linha(linha, espaco)):
        if grupo and tamanho + len(linha) + 1 > espaco:
            pedacos.append(_Bloco("\n".join([abertura, *grupo, "```"]), codigo=True))
            grupo, tamanho = [], 0
        grupo.append(linha)
        tamanho += len(linha) + 1
    if grupo:
        pedacos.append(_Bloco("\n".join([abertura, *grupo, "```"]), codigo=True))
    return pedacos


def _partir_linha(linha: str, limite: int) -> list[str]:
    return [linha[i : i + limite] for i in range(0, len(linha), limite)] or [""]


def _partir_texto(texto: str, limite: int) -> list[str]:
    """Pedaços de até `limite` caracteres, cortando entre palavras."""
    pedacos: list[str] = []
    atual = ""
    for palavra in texto.split():
        for parte in _partir_linha(palavra, limite):
            if atual and len(atual) + 1 + len(parte) > limite:
                pedacos.append(atual)
                atual = parte
            else:
                atual = f"{atual} {parte}" if atual else parte
    if atual:
        pedacos.append(atual)
    return pedacos


def _sobreposicao(blocos: list[_Bloco], sobreposicao_tokens: int) -> list[_Bloco]:
    """Fim do trecho anterior que se repete no começo do próximo (blocos inteiros quando cabem)."""
    if sobreposicao_tokens <= 0 or not blocos:
        return []
    escolhidos: list[_Bloco] = []
    for bloco in reversed(blocos):
        if _tokens([bloco, *escolhidos]) > sobreposicao_tokens:
            break
        escolhidos.insert(0, bloco)
    if escolhidos:
        return escolhidos
    ultimo = blocos[-1]
    if ultimo.codigo:  # não começa o próximo trecho no meio de um bloco de código
        return []
    limite = sobreposicao_tokens * CARACTERES_POR_TOKEN
    palavras: list[str] = []
    for palavra in reversed(ultimo.texto.split()):
        if len(" ".join([palavra, *palavras])) > limite:
            break
        palavras.insert(0, palavra)
    return [_Bloco(" ".join(palavras), codigo=False)] if palavras else []
