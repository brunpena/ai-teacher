"""Conexões com o banco, sessão por requisição e escola ativa (RLS).

- `get_db`: sessão da API, com o usuário Postgres sujeito ao RLS.
- `get_admin_db`: sessão com o dono das tabelas, que ignora o RLS. Só para
  rotas de superadmin e tarefas que atravessam escolas.

A escola ativa fica em `session.info["escola_id"]` (definida por
`core.tenancy.get_tenant`). A cada transação que começa, o listener abaixo
executa `set_config('app.escola_id', ..., true)`, o equivalente a
`SET LOCAL app.escola_id`. Assim o filtro do RLS continua valendo mesmo
depois de um `commit` no meio da requisição.

Os engines são criados no primeiro uso, para o app subir sem banco
(ex.: /health ou testes dos modelos de IA).
"""

from collections.abc import AsyncIterator
from functools import lru_cache
from uuid import UUID

from sqlalchemy import event, text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import Session

from app.config import get_settings


def normalize_url(url: str) -> str:
    """Aceita a URL do Supabase (postgresql://...) e usa o driver psycopg 3."""
    for prefixo in ("postgresql://", "postgres://"):
        if url.startswith(prefixo):
            return "postgresql+psycopg://" + url[len(prefixo) :]
    return url


def _create_engine(url: str | None, nome_variavel: str) -> AsyncEngine:
    if not url:
        raise RuntimeError(f"{nome_variavel} não configurada em backend/.env")
    connect_args = {}
    if get_settings().database_disable_prepared_statements:
        connect_args["prepare_threshold"] = None
    return create_async_engine(normalize_url(url), pool_pre_ping=True, connect_args=connect_args)


@lru_cache
def get_engine() -> AsyncEngine:
    return _create_engine(get_settings().database_url, "DATABASE_URL")


@lru_cache
def get_admin_engine() -> AsyncEngine:
    return _create_engine(get_settings().migrations_database_url, "MIGRATIONS_DATABASE_URL")


@lru_cache
def get_sessionmaker() -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(get_engine(), expire_on_commit=False)


@lru_cache
def get_admin_sessionmaker() -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(get_admin_engine(), expire_on_commit=False)


@event.listens_for(Session, "after_begin")
def _aplicar_escola_ativa(session: Session, _transaction, connection) -> None:
    escola_id = session.info.get("escola_id")
    usuario_id = session.info.get("usuario_id")
    if escola_id is None and usuario_id is None:
        return
    connection.execute(
        text(
            "select set_config('app.escola_id', :escola_id, true),"
            " set_config('app.usuario_id', :usuario_id, true)"
        ),
        {"escola_id": str(escola_id or ""), "usuario_id": str(usuario_id or "")},
    )


async def definir_escola_ativa(
    session: AsyncSession, escola_id: UUID, usuario_id: UUID | None = None
) -> None:
    """Prende a sessão a uma escola. Se já houver transação aberta, aplica nela também."""
    session.info["escola_id"] = escola_id
    session.info["usuario_id"] = usuario_id
    if session.in_transaction():
        await session.execute(
            text(
                "select set_config('app.escola_id', :escola_id, true),"
                " set_config('app.usuario_id', :usuario_id, true)"
            ),
            {"escola_id": str(escola_id), "usuario_id": str(usuario_id or "")},
        )


def definir_usuario_ativo(session: AsyncSession, usuario_id: UUID) -> None:
    """Sem escola ativa (ex.: login, trocar de escola): o RLS só mostra os vínculos do próprio usuário."""
    session.info["usuario_id"] = usuario_id


async def get_db() -> AsyncIterator[AsyncSession]:
    """Dependência do FastAPI: uma sessão por requisição, sujeita ao RLS."""
    async with get_sessionmaker()() as session:
        yield session


async def get_admin_db() -> AsyncIterator[AsyncSession]:
    """Dependência do FastAPI: sessão que ignora o RLS. Só superadmin."""
    async with get_admin_sessionmaker()() as session:
        yield session
