# Schema multi-escola com RLS

**Mensagem do commit:** `Cria o schema multi-escola com RLS e teste de isolamento`

## O que mudou
- Migration `0001` com as 14 tabelas (4 globais e 10 por escola), pgvector, busca textual e a view `estatisticas_disciplina`.
- Usuário `ai_teacher_api` sem BYPASSRLS e policies `tenant_isolation` por `escola_id` (com `nullif` contra o `''` de conexões reaproveitadas).
- Policy `membro_proprio` para o usuário ver os próprios vínculos antes de escolher a escola.
- `core/security.py` (Argon2, JWT, tokens opacos), `core/tenancy.py` (`get_tenant`) e `core/permissions.py` (`require("acao")` por papel).
- `tests/test_isolamento.py`: cada escola só vê os próprios dados, token de outra escola dá 403, sem login dá 401.
- `requirements-dev.txt` com o pytest.

## Por quê
O isolamento entre escolas fica garantido pelo banco e testado desde o início, em vez de depender de cada query lembrar de filtrar por escola.

## Arquivos principais
- `backend/alembic/versions/0001_schema_inicial.py`
- `backend/app/core/tenancy.py`
- `backend/app/core/permissions.py`
- `backend/app/core/security.py`
- `backend/tests/test_isolamento.py`
