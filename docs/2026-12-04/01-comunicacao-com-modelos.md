# Comunicação com os modelos de IA

**Mensagem do commit:** `Adiciona a comunicação com os modelos de IA no backend`

## O que mudou
- Configurações do backend lidas do `.env` com pydantic-settings (`app/core/config.py`).
- Clientes compartilhados para as APIs de LLM e de embeddings, via SDK `openai` (compatível com Ollama e provedores na nuvem).
- Funções `chat()` e `chat_stream()` para gerar respostas, e `embed_texts()` e `embed_query()` para gerar vetores.
- Novas variáveis `LLM_BASE_URL` e `EMBEDDING_BASE_URL` no `.env.example` e no README.
- `requirements.txt` com o `openai` e convertido de UTF-16 para UTF-8.
- Documentação em `docs/ia/README.md` explicando cada modelo e como ligá-los na ingestão e no chat.

## Por quê
Base para o pipeline de RAG: ingestão e chat passam a ter um único ponto de acesso aos modelos, e trocar de provedor (Ollama local ou nuvem) fica só no `.env`.

## Arquivos principais
- `backend/app/core/config.py`
- `backend/app/rag/clients.py`
- `backend/app/rag/generation/llm.py`
- `backend/app/rag/embeddings.py`
- `backend/.env.example`
- `backend/requirements.txt`
- `docs/ia/README.md`
