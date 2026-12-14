"""Chamadas ao LLM (core/ai/llm.py) com um cliente falso: o que vai para o provedor.

Modelos com raciocínio (ex.: qwen3.5 no Ollama, o padrão local) gastam o `max_tokens`
pensando e devolvem `content` vazio: o tutor respondia "o serviço de IA falhou". Com
`LLM_REASONING_EFFORT` o raciocínio é controlado só por variável de ambiente (RNF-14);
vazio, o parâmetro nem é enviado (provedores sem suporte recusariam).
"""

import asyncio
from types import SimpleNamespace

import pytest

from app.config import get_settings
from app.core.ai import llm


class ClienteFalso:
    def __init__(self):
        self.pedidos: list[dict] = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._criar))

    async def _criar(self, **kwargs):
        self.pedidos.append(kwargs)
        if kwargs.get("stream"):
            return self._stream()
        mensagem = SimpleNamespace(content="ok")
        return SimpleNamespace(model="m", usage=None, choices=[SimpleNamespace(message=mensagem)])

    async def _stream(self):
        delta = SimpleNamespace(content="ok")
        yield SimpleNamespace(model="m", usage=None, choices=[SimpleNamespace(delta=delta)])


@pytest.fixture
def cliente(monkeypatch) -> ClienteFalso:
    falso = ClienteFalso()
    monkeypatch.setattr(llm, "get_llm_client", lambda: falso)
    return falso


async def _chamar_os_dois():
    texto = await llm.chat([{"role": "user", "content": "oi"}])
    pedacos = [p async for p in llm.chat_stream([{"role": "user", "content": "oi"}])]
    return texto, pedacos


def test_sem_configuracao_nao_envia_reasoning_effort(cliente, monkeypatch):
    monkeypatch.setattr(get_settings(), "llm_reasoning_effort", None)
    assert asyncio.run(_chamar_os_dois()) == ("ok", ["ok"])
    assert all("reasoning_effort" not in pedido for pedido in cliente.pedidos)


def test_reasoning_effort_vem_da_variavel_de_ambiente(cliente, monkeypatch):
    monkeypatch.setattr(get_settings(), "llm_reasoning_effort", "none")
    asyncio.run(_chamar_os_dois())
    assert [pedido["reasoning_effort"] for pedido in cliente.pedidos] == ["none", "none"]
