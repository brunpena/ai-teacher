"""Chamadas ao LLM: resposta completa ou em streaming (para SSE)."""

from collections.abc import AsyncIterator
from dataclasses import dataclass
from typing import Literal, TypedDict

from app.config.settings import get_settings
from app.core.ai.clients import get_llm_client


def _extras() -> dict:
    """Parâmetros opcionais do provedor, ligados só por variável de ambiente (RNF-14)."""
    esforco = get_settings().llm_reasoning_effort
    return {"reasoning_effort": esforco} if esforco else {}


class ChatMessage(TypedDict):
    role: Literal["system", "user", "assistant"]
    content: str


@dataclass
class UsoTokens:
    """Uso informado pelo provedor no fim do streaming. Fica None se ele não informar."""

    modelo: str | None = None
    tokens_entrada: int | None = None
    tokens_saida: int | None = None


async def chat(
    messages: list[ChatMessage],
    *,
    temperature: float = 0.3,
    max_tokens: int | None = None,
    model: str | None = None,
    uso: UsoTokens | None = None,
) -> str:
    """Envia a conversa ao LLM e devolve a resposta inteira.

    `model` troca o modelo só nesta chamada (ex.: o tutor da disciplina usa outro); None = `LLM_MODEL`.
    Com `uso`, preenche os tokens que o provedor informar (RNF-10, RNF-11).
    """
    response = await get_llm_client().chat.completions.create(
        model=model or get_settings().llm_model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        **_extras(),
    )
    if uso is not None:
        uso.modelo = getattr(response, "model", None) or model or get_settings().llm_model
        if getattr(response, "usage", None):
            uso.tokens_entrada = response.usage.prompt_tokens
            uso.tokens_saida = response.usage.completion_tokens
    return response.choices[0].message.content or ""


async def chat_stream(
    messages: list[ChatMessage],
    *,
    temperature: float = 0.3,
    max_tokens: int | None = None,
    model: str | None = None,
    uso: UsoTokens | None = None,
) -> AsyncIterator[str]:
    """Envia a conversa ao LLM e devolve a resposta em pedaços, à medida que é gerada.

    Com `uso`, pede ao provedor o total de tokens (`stream_options.include_usage`) e preenche
    o objeto quando o stream termina (RNF-10). Sem ele, a chamada é a mesma de antes.
    """
    extra = {"stream_options": {"include_usage": True}} if uso is not None else {}
    extra.update(_extras())
    modelo = model or get_settings().llm_model
    stream = await get_llm_client().chat.completions.create(
        model=modelo,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=True,
        **extra,
    )
    if uso is not None:
        uso.modelo = modelo
    async for chunk in stream:
        if uso is not None:
            if getattr(chunk, "model", None):
                uso.modelo = chunk.model
            if getattr(chunk, "usage", None):
                uso.tokens_entrada = chunk.usage.prompt_tokens
                uso.tokens_saida = chunk.usage.completion_tokens
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content
