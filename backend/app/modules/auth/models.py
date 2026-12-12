"""Tabelas globais de conta e sessão (sem RLS): usuarios, sessoes, tokens_email."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import CITEXT, ENUM, INET
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

TipoTokenEmail = ENUM("verificacao", "recuperacao", name="tipo_token_email", create_type=False)


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, server_default=func.gen_random_uuid())
    email: Mapped[str] = mapped_column(CITEXT, unique=True)
    nome: Mapped[str]
    senha_hash: Mapped[str]
    email_verificado_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Aceite do termo de uso (RNF-04: perguntas vão para um provedor de IA)
    termos_aceitos_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    is_superadmin: Mapped[bool] = mapped_column(server_default="false")
    ativo: Mapped[bool] = mapped_column(server_default="true")
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    atualizado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Sessao(Base):
    """Refresh token (só o hash). `escola_id` nulo = sessão do superadmin sem escola."""

    __tablename__ = "sessoes"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, server_default=func.gen_random_uuid())
    usuario_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("usuarios.id"))
    escola_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("escolas.id"))
    token_hash: Mapped[str] = mapped_column(unique=True)
    expira_em: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    revogada_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    user_agent: Mapped[str | None]
    ip: Mapped[str | None] = mapped_column(INET)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class TokenEmail(Base):
    """Verificação de e-mail e recuperação de senha (RF-04, RF-05)."""

    __tablename__ = "tokens_email"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, server_default=func.gen_random_uuid())
    usuario_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("usuarios.id"))
    tipo: Mapped[str] = mapped_column(TipoTokenEmail)
    token_hash: Mapped[str] = mapped_column(unique=True)
    expira_em: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    usado_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
