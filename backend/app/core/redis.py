"""Cliente Redis compartilhado e fila de tarefas do worker (arq)."""

from typing import Any

from arq import create_pool
from arq.connections import ArqRedis, RedisSettings
from redis.asyncio import Redis

from app.config import get_settings

_redis: Redis | None = None
_fila: ArqRedis | None = None


def redis_settings() -> RedisSettings:
    return RedisSettings.from_dsn(get_settings().redis_url)


def get_redis() -> Redis:
    """Redis para contadores e cache. A conexão é aberta no primeiro comando."""
    global _redis
    if _redis is None:
        _redis = Redis.from_url(get_settings().redis_url, decode_responses=True)
    return _redis


async def get_fila() -> ArqRedis:
    global _fila
    if _fila is None:
        _fila = await create_pool(redis_settings())
    return _fila


async def enfileirar(tarefa: str, *args: Any, **kwargs: Any) -> None:
    """Coloca uma tarefa na fila do worker. `tarefa` é o nome da função registrada em app/worker.py."""
    await (await get_fila()).enqueue_job(tarefa, *args, **kwargs)


async def fechar_conexoes() -> None:
    global _redis, _fila
    if _redis is not None:
        await _redis.aclose()
        _redis = None
    if _fila is not None:
        await _fila.aclose()
        _fila = None
