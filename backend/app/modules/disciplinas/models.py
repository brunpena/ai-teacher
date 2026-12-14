"""Disciplinas, professores atribuídos, matrículas e tutor (todas sob RLS por escola)."""

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Numeric, func
from sqlalchemy.dialects.postgresql import CITEXT, ENUM
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

NIVEIS_AJUDA = ("dica", "guiado", "completo")
NivelAjuda = ENUM(*NIVEIS_AJUDA, name="nivel_ajuda", create_type=False)


class Disciplina(Base):
    __tablename__ = "disciplinas"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, server_default=func.gen_random_uuid())
    escola_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("escolas.id"))
    nome: Mapped[str]
    codigo: Mapped[str | None]  # código acadêmico opcional (RF-13)
    periodo: Mapped[str | None]
    descricao: Mapped[str | None]
    # Código que o aluno digita para entrar (RF-15, RN-16): único na escola, sem diferença de caixa
    codigo_acesso: Mapped[str] = mapped_column(CITEXT)
    # Só o hash (RN-16). Nulo: senha ainda não definida, ninguém entra
    senha_acesso_hash: Mapped[str | None]
    entradas_abertas: Mapped[bool] = mapped_column(server_default="true")  # RF-45
    arquivada: Mapped[bool] = mapped_column(server_default="false")
    arquivada_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))  # RN-17
    criado_por: Mapped[uuid.UUID] = mapped_column(ForeignKey("usuarios.id"))
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class DisciplinaProfessor(Base):
    """Professor atribuído à disciplina (RF-14, RN-03)."""

    __tablename__ = "disciplina_professores"

    disciplina_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("disciplinas.id"), primary_key=True)
    usuario_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("usuarios.id"), primary_key=True)
    escola_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("escolas.id"))


class Matricula(Base):
    """Aluno na disciplina. Removido (RF-45) fica com `ativa = false`: o histórico continua (RN-02)."""

    __tablename__ = "matriculas"

    disciplina_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("disciplinas.id"), primary_key=True)
    usuario_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("usuarios.id"), primary_key=True)
    escola_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("escolas.id"))
    ativa: Mapped[bool] = mapped_column(server_default="true")
    removida_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Tutor(Base):
    """Configuração do tutor (o "sósia") da disciplina (RF-19, RF-20). Um por disciplina."""

    __tablename__ = "tutores"

    disciplina_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("disciplinas.id"), primary_key=True)
    escola_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("escolas.id"))
    nome: Mapped[str]
    instrucoes: Mapped[str] = mapped_column(server_default="")
    nivel_ajuda: Mapped[str] = mapped_column(NivelAjuda, server_default="guiado")
    nao_resolver_provas: Mapped[bool] = mapped_column(server_default="true")  # RN-06
    modelo: Mapped[str | None]  # nulo: modelo padrão da plataforma
    temperatura: Mapped[Decimal] = mapped_column(Numeric(3, 2), server_default="0.3")
    atualizado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
