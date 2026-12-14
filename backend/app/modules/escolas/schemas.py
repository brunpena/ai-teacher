import re
import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

# Conferência básica de formato; o convite por e-mail confirma que o endereço existe
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def normalizar_email(valor: str) -> str:
    valor = valor.strip().lower()
    if not _EMAIL.match(valor):
        raise ValueError("E-mail inválido.")
    return valor


class EscolaResumo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    nome: str
    slug: str


class EscolaOut(EscolaResumo):
    ativa: bool
    criado_em: datetime


class EscolaNaLista(EscolaOut):
    """Linha do painel do superadmin: mostra se o primeiro admin já entrou."""

    admins: int
    convites_admin_pendentes: int


class EscolaCadastrar(BaseModel):
    """UC-06 / RF-10: nome, subdomínio e e-mail de quem vai administrar a escola."""

    nome: str = Field(min_length=2, max_length=120)
    slug: str = Field(min_length=2, max_length=40, pattern=r"^[a-z0-9-]{2,40}$")
    email_admin: str = Field(min_length=3, max_length=254)

    @field_validator("nome", mode="before")
    @classmethod
    def _limpar_nome(cls, valor: object) -> object:
        return valor.strip() if isinstance(valor, str) else valor

    @field_validator("slug", mode="before")
    @classmethod
    def _normalizar_slug(cls, valor: object) -> object:
        return valor.strip().lower() if isinstance(valor, str) else valor

    @field_validator("email_admin")
    @classmethod
    def _normalizar_email(cls, valor: str) -> str:
        return normalizar_email(valor)


class ConviteOut(BaseModel):
    """Sem o token: ele só existe no e-mail enviado."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str
    papel: str
    expira_em: datetime


class EscolaCadastrada(BaseModel):
    escola: EscolaOut
    convite: ConviteOut
    # False se a fila de e-mail falhou: a escola foi criada e o convite pode ser reenviado
    convite_enviado: bool


# ---------- Convites do admin (UC-08, RF-11, RF-12) ----------

# Papéis que o admin pode convidar (RF-11). O admin da escola é convidado pelo superadmin (RF-10).
PapelConvidado = Literal["professor", "aluno"]
StatusConvite = Literal["pendente", "aceito", "expirado"]
MotivoRecusa = Literal["email_invalido", "ja_e_membro", "convite_pendente"]

# Lista colada: e-mails separados por vírgula, ponto e vírgula, espaço ou quebra de linha
_SEPARADORES = re.compile(r"[\s,;]+")


def separar_emails(itens: list[str]) -> list[str]:
    """Quebra a lista colada, tira repetidos e mantém a ordem. Não valida o formato."""
    vistos: dict[str, None] = {}
    for item in itens:
        for parte in _SEPARADORES.split(item):
            if parte:
                vistos.setdefault(parte.lower(), None)
    return list(vistos)


class ConvidarMembros(BaseModel):
    """Um e-mail ou vários: cada item pode ser uma lista colada inteira."""

    emails: list[str] = Field(min_length=1)
    papel: PapelConvidado

    @field_validator("emails")
    @classmethod
    def _separar(cls, valor: list[str]) -> list[str]:
        emails = separar_emails(valor)
        if not emails:
            raise ValueError("Informe ao menos um e-mail.")
        return emails


class ConviteEnviado(ConviteOut):
    # False se a fila de e-mail falhou: o convite foi salvo e pode ser reenviado
    enviado: bool


class EmailRecusado(BaseModel):
    email: str
    motivo: MotivoRecusa


class ConvitesCriados(BaseModel):
    convidados: list[ConviteEnviado]
    recusados: list[EmailRecusado]


class ConviteNaLista(ConviteOut):
    status: StatusConvite
    criado_em: datetime
    aceito_em: datetime | None


# ---------- Membros (UC-08, RF-16) ----------

PapelMembro = Literal["admin", "professor", "aluno"]


class MembroOut(BaseModel):
    usuario_id: uuid.UUID
    nome: str
    email: str
    papel: PapelMembro
    ativo: bool
    criado_em: datetime
