"""Alembic roda com o dono das tabelas (MIGRATIONS_DATABASE_URL), não com o usuário da API.

A migration cria tabelas, tipos, roles e policies de RLS; o usuário da API
(sujeito ao RLS) não tem essa permissão.
"""

import importlib
import pkgutil
from logging.config import fileConfig

from sqlalchemy import create_engine, pool

from alembic import context
from app import modules
from app.config import get_settings
from app.database import Base
from app.database.session import normalize_url

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Importa o models.py de cada módulo para o autogenerate enxergar todas as tabelas
for modulo in pkgutil.iter_modules(modules.__path__):
    try:
        importlib.import_module(f"app.modules.{modulo.name}.models")
    except ModuleNotFoundError as exc:
        if exc.name != f"app.modules.{modulo.name}.models":
            raise

target_metadata = Base.metadata


def _url() -> str:
    url = get_settings().migrations_database_url
    if not url:
        raise RuntimeError("MIGRATIONS_DATABASE_URL não configurada em backend/.env")
    return normalize_url(url)


def run_migrations_offline() -> None:
    context.configure(
        url=_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = create_engine(_url(), poolclass=pool.NullPool)
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
