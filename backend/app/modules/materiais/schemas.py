import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

TipoMaterialLiteral = Literal["slide", "apostila", "lista", "prova", "codigo", "outro"]
StatusMaterialLiteral = Literal["pendente", "processando", "pronto", "erro"]

_SHA256 = r"^[0-9a-fA-F]{64}$"


def _sha_minusculo(valor: object) -> object:
    if isinstance(valor, str):
        valor = valor.strip().lower()
        return valor or None
    return valor


# ---------- Destinos no acervo (UC-25, RN-18 a RN-21) ----------


class Destinos(BaseModel):
    """Onde o arquivo aparece. Ao menos um ligado (RN-21); a prova só fica visível ao aluno
    se estiver em "Provas antigas"."""

    no_tutor: bool = True
    em_listas: bool = False
    em_acompanhamento: bool = False
    em_provas_antigas: bool = False
    prova_visivel_aluno: bool = False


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


class MaterialConfirmar(Destinos):
    """Passo 2: o arquivo já está no storage; a API registra o material e, se ele vai para o
    tutor, começa o processamento. Os destinos dizem em que abas ele aparece (UC-25)."""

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


class MaterialAtualizar(BaseModel):
    """Liga ou desliga destinos e corrige título e tipo (UC-25). Só os campos enviados mudam."""

    titulo: str | None = Field(default=None, min_length=1, max_length=200)
    tipo: TipoMaterialLiteral | None = None
    no_tutor: bool | None = None
    em_listas: bool | None = None
    em_acompanhamento: bool | None = None
    em_provas_antigas: bool | None = None
    prova_visivel_aluno: bool | None = None

    @field_validator("titulo", mode="before")
    @classmethod
    def _limpar_titulo(cls, valor: object) -> object:
        return valor.strip() if isinstance(valor, str) else valor

    @model_validator(mode="after")
    def _algo_para_mudar(self) -> "MaterialAtualizar":
        if not self.model_fields_set:
            raise ValueError("Informe ao menos um campo para alterar.")
        return self


# ---------- Leitura (UC-14, RF-22) ----------


class MaterialOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    disciplina_id: uuid.UUID
    titulo: str
    tipo: TipoMaterialLiteral
    # Processamento para o tutor. Fora do tutor fica "pronto" (não há o que processar)
    status: StatusMaterialLiteral
    erro: str | None
    paginas: int | None
    tamanho_bytes: int
    mime: str
    criado_em: datetime
    processado_em: datetime | None
    no_tutor: bool
    em_listas: bool
    em_acompanhamento: bool
    em_provas_antigas: bool
    prova_visivel_aluno: bool


SecaoAluno = Literal["listas", "acompanhamento", "provas_antigas"]


class MaterialPublicadoOut(BaseModel):
    """Arquivo que o aluno vê (UC-26, RN-19): sem status, erro nem quem enviou."""

    id: uuid.UUID
    disciplina_id: uuid.UUID
    titulo: str
    tipo: TipoMaterialLiteral
    secoes: list[SecaoAluno]
    paginas: int | None
    tamanho_bytes: int
    mime: str
    criado_em: datetime
    # O tutor leu este arquivo: no chat ao lado ele conhece as questões (UC-27)
    tutor_conhece: bool


class DownloadUrlOut(BaseModel):
    url: str
    expira_em: datetime
