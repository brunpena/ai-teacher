"""Materiais enviados pelo professor e os trechos com embedding (sob RLS por escola)."""

import uuid
from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import BigInteger, Computed, DateTime, ForeignKey, Identity, func
from sqlalchemy.dialects.postgresql import ENUM, TSVECTOR
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

# Dimensão do bge-m3 (migration 0001). Outro modelo de embeddings exige migration nova
EMBEDDING_DIM = 1024

TIPOS_MATERIAL = ("slide", "apostila", "lista", "prova", "codigo", "outro")
STATUS_MATERIAL = ("pendente", "processando", "pronto", "erro")
TipoMaterial = ENUM(*TIPOS_MATERIAL, name="tipo_material", create_type=False)
StatusMaterial = ENUM(*STATUS_MATERIAL, name="status_material", create_type=False)


class Material(Base):
    __tablename__ = "materiais"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, server_default=func.gen_random_uuid())
    escola_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("escolas.id"))
    disciplina_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("disciplinas.id"))
    enviado_por: Mapped[uuid.UUID] = mapped_column(ForeignKey("usuarios.id"))
    titulo: Mapped[str]
    tipo: Mapped[str] = mapped_column(TipoMaterial)
    storage_key: Mapped[str] = mapped_column(unique=True)
    mime: Mapped[str]
    tamanho_bytes: Mapped[int] = mapped_column(BigInteger)
    paginas: Mapped[int | None]
    status: Mapped[str] = mapped_column(StatusMaterial, server_default="pendente")
    erro: Mapped[str | None]
    sha256: Mapped[str | None]  # mesmo arquivo enviado de novo (UC-13)
    # Destinos do arquivo no acervo da disciplina (UC-25, RN-18 a RN-21). Ao menos um ligado.
    # `status` é o processamento para o tutor: fora do tutor o arquivo fica "pronto" e sem trechos.
    no_tutor: Mapped[bool] = mapped_column(server_default="true")
    em_listas: Mapped[bool] = mapped_column(server_default="false")
    em_acompanhamento: Mapped[bool] = mapped_column(server_default="false")
    em_provas_antigas: Mapped[bool] = mapped_column(server_default="false")
    prova_visivel_aluno: Mapped[bool] = mapped_column(server_default="false")
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    processado_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Chunk(Base):
    """Trecho do material com a página de origem e o embedding (UC-22)."""

    __tablename__ = "chunks"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    escola_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("escolas.id"))
    disciplina_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("disciplinas.id"))
    material_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("materiais.id"))
    ordem: Mapped[int]
    pagina: Mapped[int | None]
    conteudo: Mapped[str]
    tokens: Mapped[int]
    embedding: Mapped[list[float]] = mapped_column(Vector(EMBEDDING_DIM))
    # Gerada pelo banco (busca por texto); nunca é escrita pela aplicação
    tsv: Mapped[str | None] = mapped_column(
        TSVECTOR, Computed("to_tsvector('portuguese', conteudo)", persisted=True)
    )
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
