import uuid
from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.modules.escolas.schemas import EscolaResumo


class LoginEntrada(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    senha: str = Field(min_length=1, max_length=200)

    @field_validator("email")
    @classmethod
    def _normalizar_email(cls, valor: str) -> str:
        return valor.strip().lower()


class RefreshEntrada(BaseModel):
    refresh_token: str = Field(min_length=10, max_length=200)


class UsuarioOut(BaseModel):
    id: uuid.UUID
    nome: str
    email: str
    email_verificado: bool


class SessaoOut(BaseModel):
    """Quem está logado e em qual escola: base para o front escolher a navegação (RF-06)."""

    usuario: UsuarioOut
    escola: EscolaResumo | None
    papel: str | None
    is_superadmin: bool


class TokensOut(BaseModel):
    access_token: str
    refresh_token: str
    access_expira_em: datetime
    refresh_expira_em: datetime
    sessao: SessaoOut
