# Backend organizado em módulos

**Mensagem do commit:** `Organiza o backend em módulos`

## O que mudou
- Pastas antigas (`rag/`, `routers/`, `schemas/`, `services/`, `auth/`, `models/`) trocadas por `app/modules/`, `app/core/`, `app/config/` e `app/database/`.
- Clientes de IA (LLM e embeddings) movidos para `app/core/ai/`.
- Configurações em `app/config/settings.py`, com validação de `JWT_SECRET` e `INTERNAL_KEY` em produção.
- `app/database/` com SQLAlchemy async (psycopg 3), escola ativa reaplicada a cada transação, `get_db`, `get_admin_db` e suporte ao pooler do Supabase.
- Erros padronizados em `core/exceptions.py` (`{"code", "message"}`).
- Alembic lendo `MIGRATIONS_DATABASE_URL` e os `models.py` de cada módulo.
- Dependências: saiu o `sqlmodel`; entraram arq, redis, boto3, sentry-sdk, langfuse e greenlet.

## Por quê
Usar a estrutura de módulos já conhecida (controller, service, repository, schemas, policies, models) para facilitar a criação e evolução do sistema.

## Arquivos principais
- `backend/app/config/settings.py`
- `backend/app/database/session.py`
- `backend/app/core/exceptions.py`
- `backend/app/core/ai/`
- `backend/alembic/env.py`
- `backend/requirements.txt`
