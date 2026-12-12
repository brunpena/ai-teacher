"""Utilitários comuns dos testes que usam o banco do docker compose."""

import asyncio
import sys

from fastapi.testclient import TestClient
from sqlalchemy import text

from app.config import get_settings
from app.database.session import get_admin_sessionmaker

# No Windows, o psycopg assíncrono não funciona com o loop padrão (Proactor)
LOOP_FACTORY = asyncio.SelectorEventLoop if sys.platform == "win32" else None


def rodar(coro):
    return asyncio.run(coro, loop_factory=LOOP_FACTORY)


def banco_disponivel() -> bool:
    settings = get_settings()
    if not settings.database_url or not settings.migrations_database_url:
        return False

    async def _ping() -> None:
        async with get_admin_sessionmaker()() as s:
            await s.execute(text("select 1 from escolas limit 1"))

    try:
        rodar(_ping())
        return True
    except Exception:
        return False


def novo_client(app) -> TestClient:
    opcoes = {"loop_factory": LOOP_FACTORY} if LOOP_FACTORY else {}
    return TestClient(app, backend_options=opcoes)
