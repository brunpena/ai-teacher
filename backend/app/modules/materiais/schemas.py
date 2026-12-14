import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

TipoMaterialLiteral = Literal["slide", "apostila", "lista", "prova", "codigo", "outro"]
StatusMaterialLiteral = Literal["pendente", "processando", "pronto", "erro"]

_SHA256 = r"^[0-9a-fA-F]{64}$"


def _sha_minusculo(valor: object) -> object:
    if isinstance(valor, str):
        valor = valor.strip().lower()
        return valor or None
    return valor


# ---------- Envio (UC-13) ----------


class UploadUrlPedido(BaseModel):
    """Passo 1: o front descreve o arquivo e recebe a URL para enviá-lo direto ao storage."""

    nome_arquivo: str = Field(min_length=1, max_length=255)
    tipo: TipoMaterialLiteral
    tamanho_bytes: int = Field(gt=0)
    content_type: str = Field(min_length=1, max_length=120)
    # Hash do arquivo calculado no navegador: avisa de arquivo repetido antes do envio
    sha256: str | None = Field(default=None, pattern=_SHA256)
    # Material que este arquivo vai substituir (resposta "sim" ao aviso de repetido)
    substituir_id: uuid.UUID | None = None

    _sha = field_validator("sha256", mode="before")(_sha_minusculo)


class UploadUrlOut(BaseModel):
    material_id: uuid.UUID  # id do material a confirmar no passo 2
    url: str
    metodo: Literal["PUT"] = "PUT"
    headers: dict[str, str]  # enviar exatamente estes headers no PUT
    expira_em: datetime


class MaterialConfirmar(BaseModel):
    """Passo 2: o arquivo já está no storage; a API registra o material e começa o processamento."""

    material_id: uuid.UUID
    titulo: str | None = Field(default=None, max_length=200)  # vazio: nome do arquivo sem extensão
    tipo: TipoMaterialLiteral
    nome_arquivo: str = Field(min_length=1, max_length=255)
    sha256: str | None = Field(default=None, pattern=_SHA256)
    substituir_id: uuid.UUID | None = None

    _sha = field_validator("sha256", mode="before")(_sha_minusculo)

    @field_validator("titulo", mode="before")
    @classmethod
    def _limpar_titulo(cls, valor: object) -> object:
        if isinstance(valor, str):
            return valor.strip() or None
        return valor


# ---------- Leitura (UC-14, RF-22) ----------


class MaterialOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    disciplina_id: uuid.UUID
    titulo: str
    tipo: TipoMaterialLiteral
    status: StatusMaterialLiteral
    erro: str | None
    paginas: int | None
    tamanho_bytes: int
    mime: str
    criado_em: datetime
    processado_em: datetime | None


class DownloadUrlOut(BaseModel):
    url: str
    expira_em: datetime
