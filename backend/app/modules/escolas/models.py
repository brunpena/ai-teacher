import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import CITEXT, ENUM
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

PAPEIS = ("admin", "professor", "aluno")
PapelEscola = ENUM(*PAPEIS, name="papel_escola", create_type=False)


class Escola(Base):
    """Tenant. Tabela global (sem RLS): o slug é resolvido antes de haver escola ativa."""

    __tablename__ = "escolas"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, server_default=func.gen_random_uuid())
    nome: Mapped[str]
    slug: Mapped[str] = mapped_column(unique=True)
    ativa: Mapped[bool] = mapped_column(server_default="true")
    plano: Mapped[str] = mapped_column(server_default="piloto")
    limite_msgs_aluno_dia: Mapped[int] = mapped_column(server_default="50")
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class EscolaMembro(Base):
    """Papel do usuário numa escola (RN-14: um papel por escola). Sob RLS."""

    __tablename__ = "escola_membros"

    escola_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("escolas.id"), primary_key=True)
    usuario_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("usuarios.id"), primary_key=True)
    papel: Mapped[str] = mapped_column(PapelEscola)
    ativo: Mapped[bool] = mapped_column(server_default="true")
    criado_em: Mapped[datetime] = mapped_column(server_default=func.now())


class Convite(Base):
    """Convite por e-mail para entrar numa escola com um papel (RN-09). Sob RLS."""

    __tablename__ = "convites"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, server_default=func.gen_random_uuid())
    escola_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("escolas.id"))
    email: Mapped[str] = mapped_column(CITEXT)
    papel: Mapped[str] = mapped_column(PapelEscola)
    token_hash: Mapped[str] = mapped_column(unique=True)
    criado_por: Mapped[uuid.UUID] = mapped_column(ForeignKey("usuarios.id"))
    expira_em: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    aceito_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
