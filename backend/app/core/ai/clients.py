"""Clientes compartilhados para as APIs de LLM e de embeddings.

Os dois usam o protocolo da OpenAI, então funcionam com Ollama local ou
com qualquer provedor compatível, bastando trocar as variáveis do .env.
"""

from functools import lru_cache

from openai import AsyncOpenAI

from app.config.settings import get_settings


@lru_cache
def get_llm_client() -> AsyncOpenAI:
    settings = get_settings()
    return AsyncOpenAI(
        base_url=settings.llm_base_url,
        api_key=settings.llm_api_key,
        timeout=settings.llm_timeout_seconds,
    )


@lru_cache
def get_embedding_client() -> AsyncOpenAI:
    settings = get_settings()
    return AsyncOpenAI(
        base_url=settings.resolved_embedding_base_url,
        api_key=settings.resolved_embedding_api_key,
        timeout=settings.llm_timeout_seconds,
    )
