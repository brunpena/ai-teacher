"""Materiais: envio, acompanhamento, remoção e processamento no worker.

UC-13, UC-14, UC-22, RF-21, RF-22, RF-23, RF-25, RN-01, RN-03, RN-10, RN-11, RN-12, RN-13, RNF-07.

Precisa do Postgres, do Redis e do storage S3 (RustFS) do docker compose.
Os embeddings são sempre falsos (monkeypatch) e a fila do worker não é usada:
a tarefa é chamada direto.
"""

import hashlib
import json
import logging
from uuid import UUID, uuid4

import httpx
import pymupdf
import pytest
import redis
from apoio import banco_disponivel, novo_client, rodar
from arq import Retry
from sqlalchemy import text

from app.config import get_limits, get_settings
from app.core.security import criar_access_token
from app.core.storage import chave_material, get_s3
from app.database.session import definir_escola_ativa, get_admin_sessionmaker, get_sessionmaker
from app.main import app
from app.modules.materiais import service as service_mod
from app.modules.materiais import tasks
from app.modules.materiais.service import MaterialService
from app.modules.materiais.tasks import (
    MSG_FALHA_EMBEDDINGS,
    MSG_SEM_TEXTO,
    dividir_em_trechos,
    estimar_tokens,
    processar_material,
)


def _redis_disponivel() -> bool:
    try:
        return bool(redis.Redis.from_url(get_settings().redis_url).ping())
    except redis.RedisError:
        return False


def _storage_disponivel() -> bool:
    try:
        get_s3().head_bucket(Bucket=get_settings().s3_bucket)
        return True
    except Exception:
        return False


pytestmark = pytest.mark.skipif(
    not (banco_disponivel() and _redis_disponivel() and _storage_disponivel()),
    reason="Postgres com a migration, Redis e storage S3 não disponíveis",
)

DOMINIO = "@mat-test.br"
ESCOLAS = ("mat-a", "mat-b")
MEMBROS = {
    "admin-a": ("mat-a", "admin"),
    "prof-a": ("mat-a", "professor"),
    "prof2-a": ("mat-a", "professor"),  # professor da escola, mas não da disciplina
    "aluno-a": ("mat-a", "aluno"),
    "admin-b": ("mat-b", "admin"),
    "prof-b": ("mat-b", "professor"),
}
PDF = "application/pdf"


# =====================================================================
# Fixtures e apoio
# =====================================================================


async def _limpar(s) -> None:
    await s.execute(text("delete from escolas where slug = any(:s)"), {"s": list(ESCOLAS)})
    await s.execute(text("delete from usuarios where email like :d"), {"d": f"%{DOMINIO}"})


@pytest.fixture(scope="module")
def dados() -> dict[str, UUID]:
    async def _seed() -> dict[str, UUID]:
        async with get_admin_sessionmaker()() as s:
            await _limpar(s)
            ids: dict[str, UUID] = {}
            for slug in ESCOLAS:
                ids[slug] = (
                    await s.execute(
                        text("insert into escolas (nome, slug) values (:n, :s) returning id"),
                        {"n": f"Escola {slug}", "s": slug},
                    )
                ).scalar_one()
            for chave, (slug, papel) in MEMBROS.items():
                ids[chave] = (
                    await s.execute(
                        text("insert into usuarios (email, nome, senha_hash) values (:e, :n, 'x') returning id"),
                        {"e": f"{chave}{DOMINIO}", "n": chave.capitalize()},
                    )
                ).scalar_one()
                await s.execute(
                    text("insert into escola_membros (escola_id, usuario_id, papel) values (:e, :u, :p)"),
                    {"e": ids[slug], "u": ids[chave], "p": papel},
                )
            await s.commit()
            return ids

    async def _teardown() -> None:
        async with get_admin_sessionmaker()() as s:
            await _limpar(s)
            await s.commit()
        _apagar_prefixo(ids)

    ids = rodar(_seed())
    yield ids
    rodar(_teardown())


def _apagar_prefixo(ids) -> None:
    """Remove do bucket tudo o que os testes criaram nas duas escolas."""
    s3 = get_s3()
    bucket = get_settings().s3_bucket
    for slug in ESCOLAS:
        resposta = s3.list_objects_v2(Bucket=bucket, Prefix=f"escolas/{ids[slug]}/")
        for objeto in resposta.get("Contents", []):
            s3.delete_object(Bucket=bucket, Key=objeto["Key"])


@pytest.fixture(scope="module")
def client():
    with novo_client(app) as c:
        yield c


@pytest.fixture(autouse=True)
def fila(monkeypatch):
    """A fila do worker não é usada: guarda o que seria enfileirado."""
    chamadas: list[tuple] = []

    async def _enfileirar(tarefa, *args, **kwargs):
        chamadas.append((tarefa, *args))

    monkeypatch.setattr(service_mod, "enfileirar", _enfileirar)
    return chamadas


@pytest.fixture
def embeddings(monkeypatch):
    """Vetores falsos de 1024 posições; guarda os textos recebidos."""
    recebidos: list[list[str]] = []

    async def _embed(textos):
        recebidos.append(list(textos))
        return [[0.01 * (i % 7 + 1)] * 1024 for i in range(len(textos))]

    monkeypatch.setattr(tasks, "embed_texts", _embed)
    return recebidos


def _h(dados, quem: str, slug: str | None = None) -> dict[str, str]:
    escola, papel = MEMBROS[quem]
    token = criar_access_token(dados[quem], dados[escola], papel)
    return {"Authorization": f"Bearer {token}", "X-Escola-Slug": slug or escola}


def _sql(consulta: str, **params):
    async def _executar():
        async with get_admin_sessionmaker()() as s:
            resultado = await s.execute(text(consulta), params)
            linhas = list(resultado) if resultado.returns_rows else []
            await s.commit()
            return linhas

    return rodar(_executar())


def _disciplina(client, dados, nome: str, admin="admin-a", professor="prof-a") -> str:
    resposta = client.post("/disciplinas", json={"nome": nome}, headers=_h(dados, admin))
    assert resposta.status_code == 201, resposta.text
    disciplina_id = resposta.json()["id"]
    atribuida = client.post(
        f"/disciplinas/{disciplina_id}/professores",
        json={"usuario_id": str(dados[professor])},
        headers=_h(dados, admin),
    )
    assert atribuida.status_code == 200, atribuida.text
    return disciplina_id


def _pdf(paginas: list[str], fonte: str = "helv") -> bytes:
    documento = pymupdf.open()
    for conteudo in paginas:
        pagina = documento.new_page()
        if conteudo:
            pagina.insert_text((72, 72), conteudo, fontname=fonte, fontsize=11)
    dados = documento.tobytes()
    documento.close()
    return dados


def _pdf_sem_texto() -> bytes:
    """Como um PDF escaneado: só desenho, nenhum texto selecionável."""
    documento = pymupdf.open()
    pagina = documento.new_page()
    pagina.draw_rect(pymupdf.Rect(50, 50, 300, 300), color=(0, 0, 0), fill=(0.5, 0.5, 0.5))
    dados = documento.tobytes()
    documento.close()
    return dados


def _sha(conteudo: bytes) -> str:
    return hashlib.sha256(conteudo).hexdigest()


def _pedir_url(client, dados, disciplina_id, conteudo: bytes, nome="aula.pdf", quem="prof-a", **extra):
    corpo = {
        "nome_arquivo": nome,
        "tipo": "apostila",
        "tamanho_bytes": len(conteudo),
        "content_type": PDF,
        "sha256": _sha(conteudo),
        **extra,
    }
    return client.post(
        f"/disciplinas/{disciplina_id}/materiais/upload-url", json=corpo, headers=_h(dados, quem)
    )


def _put_direto(dados, material_id: str, conteudo: bytes, nome="aula.pdf", content_type=PDF, escola="mat-a"):
    get_s3().put_object(
        Bucket=get_settings().s3_bucket,
        Key=chave_material(dados[escola], UUID(material_id), nome),
        Body=conteudo,
        ContentType=content_type,
    )


def _confirmar(client, dados, disciplina_id, material_id, conteudo: bytes | None, nome="aula.pdf",
               quem="prof-a", **extra):
    corpo = {"material_id": material_id, "tipo": "apostila", "nome_arquivo": nome, **extra}
    if conteudo is not None and "sha256" not in extra:
        corpo["sha256"] = _sha(conteudo)
    return client.post(f"/disciplinas/{disciplina_id}/materiais", json=corpo, headers=_h(dados, quem))


def _enviar(client, dados, disciplina_id, conteudo: bytes, nome="aula.pdf", **extra) -> dict:
    """Upload completo pelo caminho da API (URL pré-assinada + PUT no storage + confirmação)."""
    url = _pedir_url(client, dados, disciplina_id, conteudo, nome, **extra)
    assert url.status_code == 200, url.text
    pedido = url.json()
    enviado = httpx.put(pedido["url"], content=conteudo, headers=pedido["headers"])
    assert enviado.status_code == 200, enviado.text
    confirmado = _confirmar(client, dados, disciplina_id, pedido["material_id"], conteudo, nome, **extra)
    assert confirmado.status_code == 201, confirmado.text
    return confirmado.json()


def _processar(dados, material_id: str, tentativa: int = 1, escola: str = "mat-a"):
    return rodar(processar_material({"job_try": tentativa}, str(dados[escola]), material_id))


def _material(material_id: str):
    linhas = _sql("select * from materiais where id = :i", i=material_id)
    return linhas[0] if linhas else None


def _trechos(material_id: str):
    return _sql(
        "select ordem, pagina, conteudo, tokens, escola_id, disciplina_id from chunks"
        " where material_id = :i order by ordem",
        i=material_id,
    )


def _no_storage(chave: str) -> bool:
    try:
        get_s3().head_object(Bucket=get_settings().s3_bucket, Key=chave)
        return True
    except get_s3().exceptions.ClientError:
        return False


# =====================================================================
# Envio completo e processamento (UC-13, UC-22, RF-22, RF-25)
# =====================================================================


def test_envio_completo_processa_e_libera_o_tutor(client, dados, fila, embeddings, caplog):
    disciplina_id = _disciplina(client, dados, "Algoritmos")
    conteudo = _pdf(["Capitulo 1: Variaveis\nUma variavel guarda um valor.", "Capitulo 2: Lacos\nO for repete."])

    url = _pedir_url(client, dados, disciplina_id, conteudo)
    assert url.status_code == 200, url.text
    pedido = url.json()
    assert pedido["metodo"] == "PUT" and pedido["headers"] == {"Content-Type": PDF}
    assert f"escolas/{dados['mat-a']}/materiais/{pedido['material_id']}.pdf" in pedido["url"]
    assert "expira_em" in pedido

    assert httpx.put(pedido["url"], content=conteudo, headers=pedido["headers"]).status_code == 200
    confirmado = _confirmar(client, dados, disciplina_id, pedido["material_id"], conteudo, titulo="Aula 1")
    assert confirmado.status_code == 201, confirmado.text
    material = confirmado.json()
    assert material["status"] == "pendente" and material["titulo"] == "Aula 1"
    assert material["tamanho_bytes"] == len(conteudo) and material["mime"] == PDF
    assert fila == [("processar_material", str(dados["mat-a"]), material["id"])]

    tutor = client.get(f"/disciplinas/{disciplina_id}", headers=_h(dados, "prof-a")).json()
    assert tutor["tutor_liberado"] is False

    with caplog.at_level(logging.INFO, logger="app.materiais"):
        _processar(dados, material["id"])

    status = client.get(
        f"/disciplinas/{disciplina_id}/materiais/{material['id']}", headers=_h(dados, "prof-a")
    ).json()
    assert status["status"] == "pronto" and status["erro"] is None
    assert status["paginas"] == 2 and status["processado_em"] is not None

    trechos = _trechos(material["id"])
    assert [t.pagina for t in trechos] == [1, 2]
    assert "Variaveis" in trechos[0].conteudo and "for repete" in trechos[1].conteudo
    assert all(t.escola_id == dados["mat-a"] and str(t.disciplina_id) == disciplina_id for t in trechos)
    assert embeddings == [[t.conteudo for t in trechos]]
    assert _material(material["id"]).sha256 == _sha(conteudo)

    # RF-25 / RN-10: com um material pronto o tutor é liberado
    detalhe = client.get(f"/disciplinas/{disciplina_id}", headers=_h(dados, "prof-a")).json()
    assert detalhe["tutor_liberado"] is True and detalhe["materiais_prontos"] == 1

    # RNF-07: o log registra o tempo entre pendente e pronto
    eventos = [json.loads(r.getMessage()) for r in caplog.records if r.getMessage().startswith("{")]
    [pronto] = [e for e in eventos if e["evento"] == "material_pronto"]
    assert pronto["material_id"] == material["id"] and pronto["segundos_pendente_ate_pronto"] >= 0
    assert pronto["paginas"] == 2 and pronto["trechos"] == 2


def test_titulo_padrao_e_lista(client, dados, embeddings):
    disciplina_id = _disciplina(client, dados, "Estruturas de Dados")
    primeiro = _enviar(client, dados, disciplina_id, _pdf(["Pilhas"]), nome="Aula 2 - Pilhas.pdf")
    assert primeiro["titulo"] == "Aula 2 - Pilhas"
    segundo = _enviar(client, dados, disciplina_id, _pdf(["Filas"]), nome="filas.pdf")

    for quem in ("prof-a", "admin-a"):
        lista = client.get(f"/disciplinas/{disciplina_id}/materiais", headers=_h(dados, quem))
        assert lista.status_code == 200
        assert [m["id"] for m in lista.json()] == [segundo["id"], primeiro["id"]]
        assert "storage_key" not in lista.json()[0]


def test_download_url_do_professor_e_do_admin(client, dados, embeddings):
    disciplina_id = _disciplina(client, dados, "Download")
    conteudo = _pdf(["Conteudo para baixar"])
    material = _enviar(client, dados, disciplina_id, conteudo)
    for quem in ("prof-a", "admin-a"):
        resposta = client.get(
            f"/disciplinas/{disciplina_id}/materiais/{material['id']}/download-url", headers=_h(dados, quem)
        )
        assert resposta.status_code == 200
        assert httpx.get(resposta.json()["url"]).content == conteudo


# =====================================================================
# Validações antes do envio (UC-13 fluxos alternativos, RN-13)
# =====================================================================


def test_formato_nao_aceito(client, dados):
    disciplina_id = _disciplina(client, dados, "Formatos")
    conteudo = b"qualquer coisa"
    docx = _pedir_url(client, dados, disciplina_id, conteudo, nome="aula.docx")
    assert docx.status_code == 400 and docx.json()["code"] == "FORMATO_NAO_ACEITO"
    assert "PDF" in docx.json()["message"]
    sem_extensao = _pedir_url(client, dados, disciplina_id, conteudo, nome="aula")
    assert sem_extensao.json()["code"] == "FORMATO_NAO_ACEITO"
    tipo_errado = client.post(
        f"/disciplinas/{disciplina_id}/materiais/upload-url",
        json={"nome_arquivo": "aula.pdf", "tipo": "slide", "tamanho_bytes": 10, "content_type": "text/plain"},
        headers=_h(dados, "prof-a"),
    )
    assert tipo_errado.status_code == 400 and tipo_errado.json()["code"] == "FORMATO_NAO_ACEITO"
    tipo_invalido = client.post(
        f"/disciplinas/{disciplina_id}/materiais/upload-url",
        json={"nome_arquivo": "aula.pdf", "tipo": "video", "tamanho_bytes": 10, "content_type": PDF},
        headers=_h(dados, "prof-a"),
    )
    assert tipo_invalido.status_code == 422


def test_arquivo_acima_do_limite(client, dados):
    disciplina_id = _disciplina(client, dados, "Tamanho")
    maximo = get_limits().max_upload_mb * 1024 * 1024
    resposta = client.post(
        f"/disciplinas/{disciplina_id}/materiais/upload-url",
        json={"nome_arquivo": "grande.pdf", "tipo": "apostila", "tamanho_bytes": maximo + 1, "content_type": PDF},
        headers=_h(dados, "prof-a"),
    )
    assert resposta.status_code == 400 and resposta.json()["code"] == "ARQUIVO_GRANDE"
    no_limite = client.post(
        f"/disciplinas/{disciplina_id}/materiais/upload-url",
        json={"nome_arquivo": "ok.pdf", "tipo": "apostila", "tamanho_bytes": maximo, "content_type": PDF},
        headers=_h(dados, "prof-a"),
    )
    assert no_limite.status_code == 200


def test_tamanho_real_acima_do_limite_apaga_o_arquivo(client, dados, monkeypatch):
    """O cliente pode mentir o tamanho no passo 1: a confirmação confere o arquivo de verdade."""
    disciplina_id = _disciplina(client, dados, "Tamanho real")
    monkeypatch.setattr(get_limits(), "max_upload_mb", 1)
    pedido = _pedir_url(client, dados, disciplina_id, b"x" * 10).json()
    grande = b"%PDF-" + b"x" * (1024 * 1024)
    _put_direto(dados, pedido["material_id"], grande)
    resposta = _confirmar(client, dados, disciplina_id, pedido["material_id"], grande)
    assert resposta.status_code == 400 and resposta.json()["code"] == "ARQUIVO_GRANDE"
    assert not _no_storage(chave_material(dados["mat-a"], UUID(pedido["material_id"]), "aula.pdf"))
    assert _material(pedido["material_id"]) is None


def test_limite_de_arquivos_por_disciplina(client, dados, monkeypatch):
    disciplina_id = _disciplina(client, dados, "Limite de arquivos")
    monkeypatch.setattr(get_limits(), "max_arquivos_por_disciplina", 1)
    primeiro = _enviar(client, dados, disciplina_id, _pdf(["Um"]), nome="um.pdf")
    resposta = _pedir_url(client, dados, disciplina_id, _pdf(["Dois"]), nome="dois.pdf")
    assert resposta.status_code == 409 and resposta.json()["code"] == "LIMITE_DE_ARQUIVOS"
    # Substituir não aumenta o total
    substituto = _pedir_url(
        client, dados, disciplina_id, _pdf(["Dois"]), nome="dois.pdf", substituir_id=primeiro["id"]
    )
    assert substituto.status_code == 200, substituto.text


def test_confirmar_sem_arquivo_no_storage(client, dados, fila):
    disciplina_id = _disciplina(client, dados, "Sem arquivo")
    conteudo = _pdf(["Nada"])
    pedido = _pedir_url(client, dados, disciplina_id, conteudo).json()
    resposta = _confirmar(client, dados, disciplina_id, pedido["material_id"], conteudo)
    assert resposta.status_code == 400 and resposta.json()["code"] == "ARQUIVO_NAO_ENVIADO"
    assert _material(pedido["material_id"]) is None and fila == []


def test_confirmar_com_extensao_diferente_nao_acha_o_arquivo(client, dados):
    """A chave é recalculada no servidor: trocar o nome na confirmação não aponta para outro arquivo."""
    disciplina_id = _disciplina(client, dados, "Chave do servidor")
    conteudo = _pdf(["Texto"])
    pedido = _pedir_url(client, dados, disciplina_id, conteudo).json()
    _put_direto(dados, pedido["material_id"], conteudo)
    resposta = _confirmar(client, dados, disciplina_id, pedido["material_id"], conteudo, nome="aula.docx")
    assert resposta.status_code == 400 and resposta.json()["code"] == "FORMATO_NAO_ACEITO"


def test_confirmar_duas_vezes(client, dados):
    disciplina_id = _disciplina(client, dados, "Duas vezes")
    conteudo = _pdf(["Repetido"])
    material = _enviar(client, dados, disciplina_id, conteudo)
    de_novo = _confirmar(client, dados, disciplina_id, material["id"], conteudo, sha256=None)
    assert de_novo.status_code == 409 and de_novo.json()["code"] == "MATERIAL_JA_REGISTRADO"


# =====================================================================
# Arquivo repetido e substituição (UC-13)
# =====================================================================


def test_arquivo_repetido_avisa_e_substitui(client, dados, embeddings, fila):
    disciplina_id = _disciplina(client, dados, "Repetidos")
    conteudo = _pdf(["Recursao\nUma funcao que chama a si mesma."])
    antigo = _enviar(client, dados, disciplina_id, conteudo, titulo="Aula de recursão")
    _processar(dados, antigo["id"])
    assert len(_trechos(antigo["id"])) == 1

    repetido = _pedir_url(client, dados, disciplina_id, conteudo, nome="outra.pdf")
    assert repetido.status_code == 409
    corpo = repetido.json()
    assert corpo["code"] == "MATERIAL_DUPLICADO"
    assert corpo["dados"] == {"material_id": antigo["id"], "titulo": "Aula de recursão"}
    assert "substituir" in corpo["message"]

    # Professor confirma a substituição
    novo = _enviar(client, dados, disciplina_id, conteudo, nome="outra.pdf", substituir_id=antigo["id"])
    assert novo["id"] != antigo["id"]
    assert _material(antigo["id"]) is None and _trechos(antigo["id"]) == []
    assert not _no_storage(chave_material(dados["mat-a"], UUID(antigo["id"]), "aula.pdf"))
    lista = client.get(f"/disciplinas/{disciplina_id}/materiais", headers=_h(dados, "prof-a")).json()
    assert [m["id"] for m in lista] == [novo["id"]]
    assert fila[-1] == ("processar_material", str(dados["mat-a"]), novo["id"])


def test_repetido_tambem_e_conferido_na_confirmacao(client, dados):
    disciplina_id = _disciplina(client, dados, "Repetido na confirmação")
    conteudo = _pdf(["Mesmo arquivo"])
    _enviar(client, dados, disciplina_id, conteudo)
    # Pede a URL sem sha (passa) e confirma com o sha de um arquivo que já existe
    pedido = client.post(
        f"/disciplinas/{disciplina_id}/materiais/upload-url",
        json={"nome_arquivo": "b.pdf", "tipo": "slide", "tamanho_bytes": len(conteudo), "content_type": PDF},
        headers=_h(dados, "prof-a"),
    ).json()
    _put_direto(dados, pedido["material_id"], conteudo, nome="b.pdf")
    resposta = _confirmar(client, dados, disciplina_id, pedido["material_id"], conteudo, nome="b.pdf")
    assert resposta.status_code == 409 and resposta.json()["code"] == "MATERIAL_DUPLICADO"
    assert not _no_storage(chave_material(dados["mat-a"], UUID(pedido["material_id"]), "b.pdf"))


def test_substituir_material_de_outra_disciplina(client, dados):
    uma = _disciplina(client, dados, "Substituir A")
    outra = _disciplina(client, dados, "Substituir B")
    material = _enviar(client, dados, uma, _pdf(["Material A"]))
    resposta = _pedir_url(client, dados, outra, _pdf(["Material B"]), substituir_id=material["id"])
    assert resposta.status_code == 404 and resposta.json()["code"] == "MATERIAL_NAO_ENCONTRADO"


# =====================================================================
# Permissões (RN-03, RN-11) e isolamento (RN-01)
# =====================================================================


def test_permissoes(client, dados):
    disciplina_id = _disciplina(client, dados, "Permissões")
    material = _enviar(client, dados, disciplina_id, _pdf(["Permissoes"]))
    base = f"/disciplinas/{disciplina_id}/materiais"
    corpo_url = {"nome_arquivo": "a.pdf", "tipo": "slide", "tamanho_bytes": 10, "content_type": PDF}

    # Aluno não envia, não vê a lista e não remove
    for metodo, rota, corpo in (
        ("post", f"{base}/upload-url", corpo_url),
        ("get", base, None),
        ("get", f"{base}/{material['id']}", None),
        ("get", f"{base}/{material['id']}/download-url", None),
        ("delete", f"{base}/{material['id']}", None),
    ):
        kwargs = {"headers": _h(dados, "aluno-a")}
        if corpo:
            kwargs["json"] = corpo
        resposta = getattr(client, metodo)(rota, **kwargs)
        assert resposta.status_code == 403 and resposta.json()["code"] == "SEM_PERMISSAO", rota

    # Admin vê, mas não envia nem remove (não é professor da disciplina)
    assert client.get(base, headers=_h(dados, "admin-a")).status_code == 200
    assert client.post(f"{base}/upload-url", json=corpo_url, headers=_h(dados, "admin-a")).status_code == 403
    assert client.delete(f"{base}/{material['id']}", headers=_h(dados, "admin-a")).status_code == 403

    # Professor da escola que não é desta disciplina
    for resposta in (
        client.post(f"{base}/upload-url", json=corpo_url, headers=_h(dados, "prof2-a")),
        client.get(base, headers=_h(dados, "prof2-a")),
        client.get(f"{base}/{material['id']}", headers=_h(dados, "prof2-a")),
        client.delete(f"{base}/{material['id']}", headers=_h(dados, "prof2-a")),
    ):
        assert resposta.status_code == 403 and resposta.json()["code"] == "NAO_E_PROFESSOR_DA_DISCIPLINA"
    assert _material(material["id"]) is not None


def test_disciplina_arquivada_nao_recebe_nem_perde_material(client, dados):
    disciplina_id = _disciplina(client, dados, "Arquivada")
    conteudo = _pdf(["Arquivada"])
    material = _enviar(client, dados, disciplina_id, conteudo)
    assert client.post(f"/disciplinas/{disciplina_id}/arquivar", headers=_h(dados, "admin-a")).status_code == 200

    resposta = _pedir_url(client, dados, disciplina_id, _pdf(["Outro"]))
    assert resposta.status_code == 409 and resposta.json()["code"] == "DISCIPLINA_ARQUIVADA"
    confirmar = _confirmar(client, dados, disciplina_id, str(uuid4()), conteudo)
    assert confirmar.status_code == 409 and confirmar.json()["code"] == "DISCIPLINA_ARQUIVADA"
    remover = client.delete(f"/disciplinas/{disciplina_id}/materiais/{material['id']}", headers=_h(dados, "prof-a"))
    assert remover.status_code == 409 and remover.json()["code"] == "DISCIPLINA_ARQUIVADA"
    # Somente leitura: a lista continua
    lista = client.get(f"/disciplinas/{disciplina_id}/materiais", headers=_h(dados, "prof-a"))
    assert lista.status_code == 200 and len(lista.json()) == 1


def test_isolamento_entre_escolas(client, dados):
    disciplina_a = _disciplina(client, dados, "Isolamento A")
    material_a = _enviar(client, dados, disciplina_a, _pdf(["Da escola A"]))
    disciplina_b = _disciplina(client, dados, "Isolamento B", admin="admin-b", professor="prof-b")

    # Professor da B, na própria escola, não acha a disciplina nem o material da A (o RLS esconde)
    for metodo, rota in (
        ("get", f"/disciplinas/{disciplina_a}/materiais"),
        ("get", f"/disciplinas/{disciplina_a}/materiais/{material_a['id']}"),
        ("get", f"/disciplinas/{disciplina_a}/materiais/{material_a['id']}/download-url"),
        ("delete", f"/disciplinas/{disciplina_a}/materiais/{material_a['id']}"),
    ):
        resposta = getattr(client, metodo)(rota, headers=_h(dados, "prof-b"))
        assert resposta.status_code == 404 and resposta.json()["code"] == "DISCIPLINA_NAO_ENCONTRADA", rota

    # Material da A pedido pela disciplina da B
    for rota in (
        f"/disciplinas/{disciplina_b}/materiais/{material_a['id']}",
        f"/disciplinas/{disciplina_b}/materiais/{material_a['id']}/download-url",
    ):
        resposta = client.get(rota, headers=_h(dados, "prof-b"))
        assert resposta.status_code == 404 and resposta.json()["code"] == "MATERIAL_NAO_ENCONTRADO"
    resposta = client.delete(
        f"/disciplinas/{disciplina_b}/materiais/{material_a['id']}", headers=_h(dados, "prof-b")
    )
    assert resposta.status_code == 404 and resposta.json()["code"] == "MATERIAL_NAO_ENCONTRADO"

    # Confirmar com o id do material da A na B não acha o arquivo (a chave tem a escola B)
    resposta = _confirmar(client, dados, disciplina_b, material_a["id"], _pdf(["x"]), quem="prof-b")
    assert resposta.status_code in (400, 409)
    assert _material(material_a["id"]).escola_id == dados["mat-a"]

    # Token da A usado no subdomínio da B
    resposta = client.get(f"/disciplinas/{disciplina_a}/materiais", headers=_h(dados, "prof-a", "mat-b"))
    assert resposta.status_code == 403 and resposta.json()["code"] == "ESCOLA_DIFERENTE"


def test_material_de_outra_disciplina_da_mesma_escola(client, dados):
    uma = _disciplina(client, dados, "Mesma escola A")
    outra = _disciplina(client, dados, "Mesma escola B")
    material = _enviar(client, dados, uma, _pdf(["Conteudo"]))
    resposta = client.get(f"/disciplinas/{outra}/materiais/{material['id']}", headers=_h(dados, "prof-a"))
    assert resposta.status_code == 404 and resposta.json()["code"] == "MATERIAL_NAO_ENCONTRADO"


# =====================================================================
# Remoção (UC-14, RF-23, RN-12)
# =====================================================================


def test_remover_apaga_trechos_e_arquivo(client, dados, embeddings):
    disciplina_id = _disciplina(client, dados, "Remoção")
    material = _enviar(client, dados, disciplina_id, _pdf(["Tema removido"]))
    _processar(dados, material["id"])
    assert len(_trechos(material["id"])) == 1
    chave = _material(material["id"]).storage_key
    assert _no_storage(chave)

    resposta = client.delete(f"/disciplinas/{disciplina_id}/materiais/{material['id']}", headers=_h(dados, "prof-a"))
    assert resposta.status_code == 204
    assert _material(material["id"]) is None and _trechos(material["id"]) == []
    assert not _no_storage(chave)
    detalhe = client.get(f"/disciplinas/{disciplina_id}/materiais/{material['id']}", headers=_h(dados, "prof-a"))
    assert detalhe.status_code == 404
    # RN-10: sem material pronto o tutor volta a não estar liberado
    assert client.get(f"/disciplinas/{disciplina_id}", headers=_h(dados, "prof-a")).json()["tutor_liberado"] is False
    # Remover de novo
    de_novo = client.delete(f"/disciplinas/{disciplina_id}/materiais/{material['id']}", headers=_h(dados, "prof-a"))
    assert de_novo.status_code == 404 and de_novo.json()["code"] == "MATERIAL_NAO_ENCONTRADO"


def test_ids_existentes_para_o_chat(client, dados):
    """RN-12: o chat confere quais fontes antigas ainda existem (só na escola ativa)."""
    disciplina_id = _disciplina(client, dados, "Fontes")
    ficou = _enviar(client, dados, disciplina_id, _pdf(["Fica"]), nome="fica.pdf")
    saiu = _enviar(client, dados, disciplina_id, _pdf(["Sai"]), nome="sai.pdf")
    client.delete(f"/disciplinas/{disciplina_id}/materiais/{saiu['id']}", headers=_h(dados, "prof-a"))

    async def _consultar(escola: str):
        async with get_sessionmaker()() as db:
            await definir_escola_ativa(db, dados[escola])
            return await MaterialService(db).ids_existentes(
                [UUID(ficou["id"]), UUID(saiu["id"]), uuid4()]
            )

    assert rodar(_consultar("mat-a")) == {UUID(ficou["id"])}
    assert rodar(_consultar("mat-b")) == set()  # material de outra escola não "existe" para ela


# =====================================================================
# Tarefa do worker (UC-22)
# =====================================================================


def _registrar_direto(client, dados, conteudo: bytes, nome_disciplina: str, sha=None) -> tuple[str, str]:
    disciplina_id = _disciplina(client, dados, nome_disciplina)
    material = _enviar(client, dados, disciplina_id, conteudo, **({"sha256": sha} if sha else {}))
    return disciplina_id, material["id"]


def test_pdf_com_codigo_preserva_o_bloco(client, dados, embeddings):
    conteudo = _pdf(["def soma(a, b):\n    return a + b\n\nprint(soma(1, 2))"], fonte="cour")
    _, material_id = _registrar_direto(client, dados, conteudo, "Código")
    _processar(dados, material_id)
    [trecho] = _trechos(material_id)
    assert trecho.conteudo.startswith("```") and trecho.conteudo.rstrip().endswith("```")
    assert "def soma(a, b):" in trecho.conteudo and "return a + b" in trecho.conteudo


def test_pdf_sem_texto_vira_erro(client, dados, embeddings):
    _, material_id = _registrar_direto(client, dados, _pdf_sem_texto(), "Escaneado")
    _processar(dados, material_id)
    material = _material(material_id)
    assert material.status == "erro" and material.erro == MSG_SEM_TEXTO
    assert _trechos(material_id) == [] and embeddings == []


def test_pdf_com_paginas_demais_vira_erro(client, dados, embeddings, monkeypatch):
    _, material_id = _registrar_direto(client, dados, _pdf(["um", "dois", "tres"]), "Páginas demais")
    monkeypatch.setattr(get_limits(), "max_paginas_por_arquivo", 2)
    _processar(dados, material_id)
    material = _material(material_id)
    assert material.status == "erro"
    assert material.erro == "O arquivo tem 3 páginas; o limite é 2 páginas por arquivo."
    assert _trechos(material_id) == []


def test_arquivo_que_nao_e_pdf_vira_erro(client, dados, embeddings):
    disciplina_id = _disciplina(client, dados, "Não é PDF")
    conteudo = b"isto nao e um pdf"
    pedido = _pedir_url(client, dados, disciplina_id, conteudo).json()
    _put_direto(dados, pedido["material_id"], conteudo)
    assert _confirmar(client, dados, disciplina_id, pedido["material_id"], conteudo).status_code == 201
    _processar(dados, pedido["material_id"])
    material = _material(pedido["material_id"])
    assert material.status == "erro" and "PDF válido" in material.erro


def _enviar_texto(client, dados, disciplina_id, conteudo: bytes, nome: str, mime: str) -> str:
    pedido = _pedir_url(client, dados, disciplina_id, conteudo, nome=nome, content_type=mime)
    assert pedido.status_code == 200, pedido.text
    enviado = httpx.put(pedido.json()["url"], content=conteudo, headers=pedido.json()["headers"])
    assert enviado.status_code == 200, enviado.text
    material_id = pedido.json()["material_id"]
    confirmado = _confirmar(client, dados, disciplina_id, material_id, conteudo, nome=nome)
    assert confirmado.status_code == 201, confirmado.text
    return material_id


def test_texto_e_markdown_viram_trechos_da_pagina_1(client, dados, embeddings):
    """UC-13: TXT e MD entram como material; o texto inteiro é a página 1."""
    disciplina_id = _disciplina(client, dados, "Texto")
    txt = "Laço for percorre uma sequência.\r\nExemplo: for i in range(3): print(i)".encode("cp1252")
    txt_id = _enviar_texto(client, dados, disciplina_id, txt, "aula.txt", "text/plain")
    md_id = _enviar_texto(client, dados, disciplina_id, "# Funções\n\nUma função agrupa código.".encode(), "aula.md", "text/markdown")
    for material_id in (txt_id, md_id):
        _processar(dados, material_id)
        material = _material(material_id)
        assert material.status == "pronto" and material.paginas == 1
        assert {t.pagina for t in _trechos(material_id)} == {1}
    assert "Laço for" in _trechos(txt_id)[0].conteudo


def test_texto_vazio_vira_erro(client, dados, embeddings):
    disciplina_id = _disciplina(client, dados, "Texto vazio")
    material_id = _enviar_texto(client, dados, disciplina_id, b" \n\n ", "vazio.txt", "text/plain")
    _processar(dados, material_id)
    material = _material(material_id)
    assert material.status == "erro" and material.erro == MSG_SEM_TEXTO


def test_sha256_real_e_gravado(client, dados, embeddings):
    conteudo = _pdf(["Hash"])
    _, material_id = _registrar_direto(client, dados, conteudo, "Hash errado", sha="0" * 64)
    assert _material(material_id).sha256 == "0" * 64
    _processar(dados, material_id)
    assert _material(material_id).sha256 == _sha(conteudo)


def test_falha_nos_embeddings_tenta_de_novo_e_depois_marca_erro(client, dados, monkeypatch):
    chamadas = []

    async def _falha(textos):
        chamadas.append(len(textos))
        raise RuntimeError("provedor fora do ar")

    monkeypatch.setattr(tasks, "embed_texts", _falha)
    _, material_id = _registrar_direto(client, dados, _pdf(["Texto que falha"]), "Retry")
    maximo = get_limits().max_tentativas_processamento

    for tentativa in range(1, maximo + 1):
        with pytest.raises(Retry):
            _processar(dados, material_id, tentativa)
        material = _material(material_id)
        assert material.status == "processando" and material.erro is None

    _processar(dados, material_id, maximo + 1)  # última: não volta para a fila
    material = _material(material_id)
    assert material.status == "erro" and material.erro == MSG_FALHA_EMBEDDINGS
    assert _trechos(material_id) == []
    assert len(chamadas) == maximo + 1


def test_falha_temporaria_seguida_de_sucesso(client, dados, monkeypatch):
    estado = {"falhou": False}

    async def _instavel(textos):
        if not estado["falhou"]:
            estado["falhou"] = True
            raise TimeoutError("demorou")
        return [[0.5] * 1024 for _ in textos]

    monkeypatch.setattr(tasks, "embed_texts", _instavel)
    _, material_id = _registrar_direto(client, dados, _pdf(["Instavel"]), "Instável")
    with pytest.raises(Retry):
        _processar(dados, material_id, 1)
    _processar(dados, material_id, 2)
    assert _material(material_id).status == "pronto" and len(_trechos(material_id)) == 1


def test_embeddings_com_dimensao_errada_e_falha(client, dados, monkeypatch):
    async def _curto(textos):
        return [[0.1] * 3 for _ in textos]

    monkeypatch.setattr(tasks, "embed_texts", _curto)
    _, material_id = _registrar_direto(client, dados, _pdf(["Dimensao"]), "Dimensão")
    with pytest.raises(Retry):
        _processar(dados, material_id, 1)


def test_material_removido_antes_do_processamento(client, dados, embeddings):
    disciplina_id, material_id = _registrar_direto(client, dados, _pdf(["Some"]), "Sumiu")
    client.delete(f"/disciplinas/{disciplina_id}/materiais/{material_id}", headers=_h(dados, "prof-a"))
    assert _processar(dados, material_id) is None
    assert embeddings == [] and _trechos(material_id) == []


def test_material_removido_durante_o_processamento(client, dados, monkeypatch):
    """UC-22: removido no meio, a tarefa para, não deixa trecho e apaga o arquivo."""
    disciplina_id, material_id = _registrar_direto(client, dados, _pdf(["Removido no meio"]), "Durante")
    chave = _material(material_id).storage_key

    async def _remove_no_meio(textos):
        async with get_admin_sessionmaker()() as s:  # outra conexão, como a API faria
            await s.execute(text("delete from materiais where id = :i"), {"i": material_id})
            await s.commit()
        return [[0.2] * 1024 for _ in textos]

    monkeypatch.setattr(tasks, "embed_texts", _remove_no_meio)
    _processar(dados, material_id)
    assert _material(material_id) is None and _trechos(material_id) == []
    assert not _no_storage(chave)


def test_material_removido_quando_a_falha_acontece(client, dados, monkeypatch):
    disciplina_id, material_id = _registrar_direto(client, dados, _pdf(["Falha e some"]), "Falha e some")

    async def _remove_e_falha(textos):
        async with get_admin_sessionmaker()() as s:
            await s.execute(text("delete from materiais where id = :i"), {"i": material_id})
            await s.commit()
        raise RuntimeError("fora do ar")

    monkeypatch.setattr(tasks, "embed_texts", _remove_e_falha)
    _processar(dados, material_id)  # não volta para a fila: o material não existe mais
    assert _material(material_id) is None


def test_processar_de_novo_nao_duplica_trechos(client, dados, embeddings):
    _, material_id = _registrar_direto(client, dados, _pdf(["Uma vez", "Duas vezes"]), "Idempotente")
    _processar(dados, material_id)
    _processar(dados, material_id)
    assert [t.ordem for t in _trechos(material_id)] == [0, 1]


def test_tarefa_registrada_no_worker():
    from app.worker import WorkerSettings

    [funcao] = [f for f in WorkerSettings.functions if getattr(f, "name", None) == "processar_material"]
    assert funcao.max_tries == get_limits().max_tentativas_processamento + 1


# =====================================================================
# Divisão em trechos (funções puras)
# =====================================================================


def test_estimar_tokens():
    assert estimar_tokens("") == 0
    assert estimar_tokens("abcd") == 1
    assert estimar_tokens("abcde") == 2
    assert estimar_tokens("x" * 3200) == 800


def test_trechos_respeitam_tamanho_e_sobreposicao():
    paragrafos = [f"Paragrafo {i}. " + "palavra " * 60 for i in range(30)]  # ~124 tokens cada
    trechos = dividir_em_trechos([(1, "\n\n".join(paragrafos))], 400, 150)
    assert len(trechos) > 3
    assert all(t.tokens <= 400 for t in trechos)
    assert all(t.pagina == 1 for t in trechos)
    # Cada trecho começa com o último parágrafo do anterior (sobreposição)
    for anterior, atual in zip(trechos, trechos[1:]):
        ultimo = anterior.conteudo.split("\n\n")[-1]
        assert atual.conteudo.startswith(ultimo)
    # Nenhum parágrafo se perde
    texto = "\n\n".join(t.conteudo for t in trechos)
    assert all(p.strip() in texto for p in paragrafos)


def test_trechos_nao_passam_de_uma_pagina_para_outra():
    trechos = dividir_em_trechos([(1, "Pagina um."), (3, "Pagina tres.")], 800, 100)
    assert [(t.pagina, t.conteudo) for t in trechos] == [(1, "Pagina um."), (3, "Pagina tres.")]


def test_bloco_de_codigo_nao_e_partido_quando_cabe():
    codigo = "```python\n" + "\n".join(f"x{i} = {i}" for i in range(40)) + "\n```"
    texto = "palavra " * 250 + "\n\n" + codigo + "\n\n" + "fim " * 50
    trechos = dividir_em_trechos([(2, texto)], 300, 50)
    com_codigo = [t for t in trechos if "```python" in t.conteudo]
    assert len(com_codigo) == 1 and codigo in com_codigo[0].conteudo


def test_bloco_de_codigo_grande_e_partido_com_cercas():
    codigo = "```python\n" + "\n".join(f"valor_{i} = {i} * {i}" for i in range(300)) + "\n```"
    trechos = dividir_em_trechos([(1, codigo)], 200, 50)
    assert len(trechos) > 1
    for trecho in trechos:
        assert trecho.tokens <= 200
        assert trecho.conteudo.startswith("```python") and trecho.conteudo.endswith("```")
    juntado = "\n".join(t.conteudo for t in trechos)
    assert all(f"valor_{i} = {i} * {i}" in juntado for i in range(300))


def test_paragrafo_gigante_e_partido_entre_palavras():
    texto = " ".join(f"p{i}" for i in range(2000))
    trechos = dividir_em_trechos([(1, texto)], 100, 20)
    assert all(t.tokens <= 100 for t in trechos)
    assert all(not t.conteudo.startswith(" ") for t in trechos)
    juntado = " ".join(t.conteudo for t in trechos)
    assert "p0" in juntado and "p1999" in juntado


def test_titulo_vai_para_o_trecho_do_conteudo():
    texto = "corpo " * 70 + "\n\n## Secao Nova\n\n" + "conteudo " * 40
    trechos = dividir_em_trechos([(1, texto)], 120, 0)
    assert len(trechos) == 2
    assert not trechos[0].conteudo.endswith("## Secao Nova")
    assert trechos[1].conteudo.startswith("## Secao Nova")


# =====================================================================
# Acervo: destinos, listas, acompanhamento e provas antigas (UC-25, UC-26, RN-18 a RN-21)
# =====================================================================


def _matricular(dados, disciplina_id: str, aluno: str = "aluno-a") -> None:
    _sql(
        "insert into matriculas (disciplina_id, usuario_id, escola_id) values (:d, :u, :e)",
        d=disciplina_id, u=dados[aluno], e=dados["mat-a"],
    )


def _patch(client, dados, disciplina_id, material_id, quem="prof-a", **campos):
    return client.patch(
        f"/disciplinas/{disciplina_id}/materiais/{material_id}", json=campos, headers=_h(dados, quem)
    )


def _publicados(client, dados, disciplina_id, quem="aluno-a"):
    return client.get(f"/disciplinas/{disciplina_id}/materiais/publicados", headers=_h(dados, quem))


def test_lista_fora_do_tutor_nao_e_processada_e_aparece_ao_aluno(client, dados, fila, embeddings):
    disciplina_id = _disciplina(client, dados, "Acervo listas")
    _matricular(dados, disciplina_id)
    conteudo = _pdf(["Lista 1\n1) Some dois numeros."])

    material = _enviar(
        client, dados, disciplina_id, conteudo, "lista1.pdf", titulo="Lista 1", no_tutor=False, em_listas=True
    )
    # RN-18: fora do tutor não há o que processar; não libera o tutor (RN-10)
    assert material["status"] == "pronto" and material["no_tutor"] is False and material["em_listas"] is True
    assert fila == []
    assert client.get(f"/disciplinas/{disciplina_id}", headers=_h(dados, "prof-a")).json()["tutor_liberado"] is False

    publicados = _publicados(client, dados, disciplina_id)
    assert publicados.status_code == 200, publicados.text
    [item] = publicados.json()
    assert item["id"] == material["id"] and item["secoes"] == ["listas"] and item["tutor_conhece"] is False
    assert "status" not in item and "erro" not in item

    url = client.get(
        f"/disciplinas/{disciplina_id}/materiais/publicados/{material['id']}/download-url",
        headers=_h(dados, "aluno-a"),
    )
    assert url.status_code == 200 and material["id"] in url.json()["url"]


def test_ligar_e_desligar_do_tutor(client, dados, fila, embeddings):
    disciplina_id = _disciplina(client, dados, "Acervo ligar")
    _matricular(dados, disciplina_id)
    conteudo = _pdf(["Lista 2\n1) Faca um laco que conte ate 10."])
    material = _enviar(client, dados, disciplina_id, conteudo, "lista2.pdf", no_tutor=False, em_listas=True)

    # Ligar ao tutor depois: volta a "pendente" e entra na fila (UC-25)
    ligado = _patch(client, dados, disciplina_id, material["id"], no_tutor=True)
    assert ligado.status_code == 200, ligado.text
    assert ligado.json()["status"] == "pendente" and ligado.json()["em_listas"] is True
    assert fila == [("processar_material", str(dados["mat-a"]), material["id"])]
    _processar(dados, material["id"])
    assert len(_trechos(material["id"])) == 1
    assert _publicados(client, dados, disciplina_id).json()[0]["tutor_conhece"] is True
    assert client.get(f"/disciplinas/{disciplina_id}", headers=_h(dados, "prof-a")).json()["tutor_liberado"] is True

    # Desligar: os trechos saem na hora (RN-18) e o arquivo continua na aba de listas
    desligado = _patch(client, dados, disciplina_id, material["id"], no_tutor=False)
    assert desligado.status_code == 200, desligado.text
    assert desligado.json()["status"] == "pronto" and desligado.json()["em_listas"] is True
    assert _trechos(material["id"]) == []
    assert _no_storage(_material(material["id"]).storage_key)
    assert client.get(f"/disciplinas/{disciplina_id}", headers=_h(dados, "prof-a")).json()["tutor_liberado"] is False

    # Título e tipo também podem ser corrigidos
    corrigido = _patch(client, dados, disciplina_id, material["id"], titulo="  Lista 2 — Laços ", tipo="lista")
    assert corrigido.json()["titulo"] == "Lista 2 — Laços" and corrigido.json()["tipo"] == "lista"


def test_desligar_do_tutor_durante_o_processamento(client, dados, fila, embeddings):
    disciplina_id = _disciplina(client, dados, "Acervo corrida")
    conteudo = _pdf(["Apostila\nTexto qualquer."])
    material = _enviar(client, dados, disciplina_id, conteudo, "apostila.pdf", em_acompanhamento=True)
    assert material["status"] == "pendente"

    assert _patch(client, dados, disciplina_id, material["id"], no_tutor=False).status_code == 200
    _processar(dados, material["id"])  # a tarefa já estava na fila

    linha = _material(material["id"])
    assert linha.status == "pronto" and _trechos(material["id"]) == []
    assert _no_storage(linha.storage_key)  # o arquivo continua no acompanhamento


def test_sem_destino_e_recusado(client, dados, fila, embeddings):
    disciplina_id = _disciplina(client, dados, "Acervo sem destino")
    conteudo = _pdf(["Algo\nTexto."])
    url = _pedir_url(client, dados, disciplina_id, conteudo, "nada.pdf").json()
    _put_direto(dados, url["material_id"], conteudo, "nada.pdf")
    recusado = _confirmar(client, dados, disciplina_id, url["material_id"], conteudo, "nada.pdf", no_tutor=False)
    assert recusado.status_code == 400 and recusado.json()["code"] == "SEM_DESTINO"
    # Recusado depois do envio: o arquivo não fica órfão no storage
    assert not _no_storage(chave_material(dados["mat-a"], UUID(url["material_id"]), "nada.pdf"))

    material = _enviar(client, dados, disciplina_id, conteudo, "algo.pdf")
    tirar_tudo = _patch(client, dados, disciplina_id, material["id"], no_tutor=False)
    assert tirar_tudo.status_code == 400 and tirar_tudo.json()["code"] == "SEM_DESTINO"
    assert _patch(client, dados, disciplina_id, material["id"]).status_code == 422  # nada para mudar


def test_provas_antigas_so_aparecem_ao_aluno_se_o_professor_liberar(client, dados, fila, embeddings):
    disciplina_id = _disciplina(client, dados, "Acervo provas")
    _matricular(dados, disciplina_id)
    conteudo = _pdf(["Prova 2025\n1) Explique o que e um vetor."])
    prova = _enviar(client, dados, disciplina_id, conteudo, "p1.pdf", tipo="prova", em_provas_antigas=True)
    assert prova["no_tutor"] is True and prova["prova_visivel_aluno"] is False

    # RN-19: oculta por padrão, inclusive para baixar direto pelo id
    assert _publicados(client, dados, disciplina_id).json() == []
    escondida = client.get(
        f"/disciplinas/{disciplina_id}/materiais/publicados/{prova['id']}/download-url", headers=_h(dados, "aluno-a")
    )
    assert escondida.status_code == 404
    rota_do_professor = client.get(
        f"/disciplinas/{disciplina_id}/materiais/{prova['id']}/download-url", headers=_h(dados, "aluno-a")
    )
    assert rota_do_professor.status_code == 403

    liberada = _patch(client, dados, disciplina_id, prova["id"], prova_visivel_aluno=True)
    assert liberada.json()["prova_visivel_aluno"] is True
    [item] = _publicados(client, dados, disciplina_id).json()
    assert item["secoes"] == ["provas_antigas"]

    # Tirar de "Provas antigas" também esconde do aluno
    movida = _patch(client, dados, disciplina_id, prova["id"], em_provas_antigas=False)
    assert movida.json()["prova_visivel_aluno"] is False
    assert _publicados(client, dados, disciplina_id).json() == []


def test_substituir_mantem_os_destinos_do_antigo(client, dados, fila, embeddings):
    disciplina_id = _disciplina(client, dados, "Acervo substituir")
    conteudo = _pdf(["Lista 3\n1) Ordene um vetor."])
    antigo = _enviar(client, dados, disciplina_id, conteudo, "l3.pdf", no_tutor=False, em_listas=True)
    novo = _enviar(client, dados, disciplina_id, conteudo, "l3.pdf", substituir_id=antigo["id"])
    assert novo["em_listas"] is True and novo["no_tutor"] is True
    assert _material(antigo["id"]) is None


def test_acervo_permissoes(client, dados, fila, embeddings):
    disciplina_id = _disciplina(client, dados, "Acervo permissões")
    material = _enviar(client, dados, disciplina_id, _pdf(["Lista\nTexto."]), "l.pdf", em_listas=True)

    # Aluno sem matrícula ativa não vê (RN-02); professor e admin usam a rota deles
    assert _publicados(client, dados, disciplina_id).status_code in (403, 404)
    assert _publicados(client, dados, disciplina_id, quem="prof-a").json()["code"] == "SEM_PERMISSAO"
    # Só o professor atribuído liga e desliga destinos (RN-03)
    assert _patch(client, dados, disciplina_id, material["id"], quem="admin-a", em_listas=False).status_code == 403
    assert _patch(client, dados, disciplina_id, material["id"], quem="aluno-a", em_listas=False).status_code == 403
    assert _patch(client, dados, disciplina_id, material["id"], quem="prof2-a", em_listas=False).status_code in (403, 404)
    # Outra escola (RN-01)
    outra = _patch(client, dados, disciplina_id, material["id"], quem="prof-b", em_listas=False)
    assert outra.status_code == 404

    # Disciplina arquivada (RN-11): somente leitura
    _sql("update disciplinas set arquivada = true, arquivada_em = now() where id = :d", d=disciplina_id)
    arquivada = _patch(client, dados, disciplina_id, material["id"], em_acompanhamento=True)
    assert arquivada.status_code == 409 and arquivada.json()["code"] == "DISCIPLINA_ARQUIVADA"
