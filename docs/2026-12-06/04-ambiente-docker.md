# Ambiente local com Docker e load balancer

**Mensagem do commit:** `Sobe o ambiente local com Docker e load balancer`

## O que mudou
- `backend/Dockerfile` (Python 3.14) e `.dockerignore`.
- `infra/docker-compose.yml`: Nginx na porta 8000 com 2 réplicas da API, worker, migrate, Postgres (porta 5433), Redis e RustFS no lugar do MinIO.
- `infra/nginx/nginx.conf` com `least_conn`, re-resolução das réplicas e SSE sem buffer.
- `infra/render.yaml` para o deploy (API com 2 instâncias, worker e Redis).
- `backend/.env.example` com todas as variáveis.

## Por quê
Rodar localmente a mesma topologia da produção (load balancer, várias réplicas e worker). A porta 5433 evita o Postgres já instalado no Windows, e o MinIO não publica mais imagens.

## Arquivos principais
- `infra/docker-compose.yml`
- `infra/nginx/nginx.conf`
- `infra/render.yaml`
- `backend/Dockerfile`
