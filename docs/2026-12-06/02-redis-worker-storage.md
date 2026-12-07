# Redis, worker, storage e observabilidade

**Mensagem do commit:** `Adiciona Redis, worker, storage e observabilidade`

## O que mudou
- `core/redis.py` com a conexão do Redis e a fila do arq (`enfileirar`).
- Worker do arq em `app/worker.py` com a tarefa `ping`.
- Rate limit com slowapi guardando no Redis (com fallback em memória).
- `core/storage.py` para S3 compatível: URLs assinadas de upload e download e criação do bucket com CORS.
- `core/observability.py`: logs JSON com `request_id`, Sentry e checagem do `X-Internal-Key`.
- `main.py` registra os handlers de erro, o rate limit e os middlewares.

## Por quê
Peças compartilhadas que a arquitetura multi-escola precisa antes dos módulos: fila para processar materiais, limite de requisições entre réplicas, arquivos fora da API e rastreio das requisições.

## Arquivos principais
- `backend/app/main.py`
- `backend/app/worker.py`
- `backend/app/core/redis.py`
- `backend/app/core/storage.py`
- `backend/app/core/observability.py`
- `backend/app/core/rate_limit.py`
