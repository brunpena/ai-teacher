"""Conversas e mensagens com o tutor (sob RLS por escola)."""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import BigInteger, DateTime, ForeignKey, Identity, SmallInteger, func
from sqlalchemy.dialects.postgresql import ENUM, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

AUTORES = ("aluno", "tutor")
AutorMensagem = ENUM(*AUTORES, name="autor_mensagem", create_type=False)


class Conversa(Base):
    __tablename__ = "conversas"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, server_default=func.gen_random_uuid())
    escola_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("escolas.id"))
    disciplina_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("disciplinas.id"))
    # Dono da conversa: o aluno ou, numa conversa de teste, o professor (UC-15)
    aluno_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("usuarios.id"))
    titulo: Mapped[str | None]
    # Área de teste do professor (UC-15): fora do painel e do limite diário
    teste: Mapped[bool] = mapped_column(server_default="false")
    # Arquivo que o aluno está vendo com o tutor ao lado (UC-27); some se o material for removido
    material_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("materiais.id", ondelete="SET NULL"))
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    atualizado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Mensagem(Base):
    __tablename__ = "mensagens"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    escola_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("escolas.id"))
    conversa_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("conversas.id"))
    autor: Mapped[str] = mapped_column(AutorMensagem)
    conteudo: Mapped[str]
    # Lista de {chunk_id, material_id, titulo, pagina} (RF-31)
    fontes: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, server_default="[]")
    modelo: Mapped[str | None]
    tokens_entrada: Mapped[int | None]
    tokens_saida: Mapped[int | None]
    latencia_ms: Mapped[int | None]
    avaliacao: Mapped[int | None] = mapped_column(SmallInteger)  # -1 ou 1 (RF-33)
    # Só em mensagens do aluno: True = assunto novo, False = continuação (RF-42, RN-15)
    pergunta_nova: Mapped[bool | None]
    pergunta_reescrita: Mapped[str | None]  # pergunta completa usada na busca (RF-43)
    assunto: Mapped[str | None]  # rótulo curto; continuação herda o da pergunta original (RF-38)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
