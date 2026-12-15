"""Regras de envio de material (RN-13, UC-13). Funções puras: recebem o que já foi lido e os limites.

Quem pode enviar, ver e remover (professor atribuído, admin só vê) é conferido
pelo `DisciplinaService` (`obter_para_professor`, `obter_para_gerenciar`).
"""

from app.core.exceptions import AppError, ConflictError
from app.modules.materiais.models import Material

# Tipo de conteúdo esperado para cada extensão. O processamento (UC-22) lê PDF e texto
# puro (TXT, Markdown); outra extensão em TIPOS_ACEITOS sem entrada aqui continua recusada.
MIME_POR_EXTENSAO = {"pdf": "application/pdf", "txt": "text/plain", "md": "text/markdown"}
MIMES_DE_TEXTO = {"text/plain", "text/markdown"}

BYTES_POR_MB = 1024 * 1024


def extensao(nome_arquivo: str) -> str:
    return nome_arquivo.rsplit(".", 1)[-1].lower() if "." in nome_arquivo else ""


def mime_aceito(nome_arquivo: str, tipos_aceitos: list[str]) -> str | None:
    """Tipo de conteúdo do arquivo, se a extensão é aceita; senão None."""
    ext = extensao(nome_arquivo)
    if ext not in {t.lower().lstrip(".") for t in tipos_aceitos}:
        return None
    return MIME_POR_EXTENSAO.get(ext)


def garantir_formato_aceito(nome_arquivo: str, content_type: str | None, tipos_aceitos: list[str]) -> str:
    """RN-13: só os formatos de TIPOS_ACEITOS (PDF, TXT e MD). Devolve o tipo de conteúdo esperado."""
    mime = mime_aceito(nome_arquivo, tipos_aceitos)
    recebido = (content_type or "").split(";", 1)[0].strip().lower()
    if mime is None or (content_type is not None and recebido != mime):
        formatos = ", ".join(t.upper() for t in tipos_aceitos)
        raise AppError(
            f"Formato não aceito. Envie arquivos {formatos}; PDF precisa ter texto selecionável.",
            code="FORMATO_NAO_ACEITO",
        )
    return mime


def garantir_tamanho(tamanho_bytes: int, max_upload_mb: int) -> None:
    if tamanho_bytes > max_upload_mb * BYTES_POR_MB:
        raise AppError(
            f"O arquivo passa do limite de {max_upload_mb} MB.", code="ARQUIVO_GRANDE"
        )


def garantir_vaga(total_materiais: int, max_arquivos: int) -> None:
    if total_materiais >= max_arquivos:
        raise ConflictError(
            f"A disciplina já tem {max_arquivos} materiais, o máximo permitido."
            " Remova algum para enviar outro.",
            code="LIMITE_DE_ARQUIVOS",
        )


def garantir_nao_repetido(existente: Material | None) -> None:
    """UC-13: mesmo arquivo de novo. A tela pergunta se deve substituir (reenvia com `substituir_id`)."""
    if existente is not None:
        raise ConflictError(
            f'Este arquivo já foi enviado nesta disciplina como "{existente.titulo}". Deseja substituir?',
            code="MATERIAL_DUPLICADO",
            dados={"material_id": str(existente.id), "titulo": existente.titulo},
        )


def titulo_padrao(nome_arquivo: str) -> str:
    """Nome do arquivo sem a extensão, para quando o professor não dá um título."""
    base = nome_arquivo.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
    titulo = base.rsplit(".", 1)[0] if "." in base else base
    return titulo.strip()[:200] or "Material"
