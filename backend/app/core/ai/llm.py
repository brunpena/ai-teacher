"""Chamadas ao LLM: resposta completa ou em streaming (para SSE)."""

from collections.abc import AsyncIterator
from typing import Literal, TypedDict

from app.config.settings import get_settings
from app.core.ai.clients import get_llm_client


class ChatMessage(TypedDict):
    role: Literal["system", "user", "assistant"]
    content: str


async def chat(
    messages: list[ChatMessage],
    *,
    temperature: float = 0.3,
    max_tokens: int | None = None,
) -> str:
    """Envia a conversa ao LLM e devolve a resposta inteira."""
    response = await get_llm_client().chat.completions.create(
        model=get_settings().llm_model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content or ""


async def chat_stream(
    messages: list[ChatMessage],
    *,
    temperature: float = 0.3,
    max_tokens: int | None = None,
) -> AsyncIterator[str]:
    """Envia a conversa ao LLM e devolve a resposta em pedaços, à medida que é gerada."""
    stream = await get_llm_client().chat.completions.create(
        model=get_settings().llm_model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=True,
    )
    async for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content
