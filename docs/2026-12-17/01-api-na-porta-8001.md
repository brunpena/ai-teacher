# API local na porta 8001

**Mensagem do commit:** `chore: API local na porta 8001 para rodar junto com outros projetos`

## O que mudou
- `npm run dev` sobe a API com `--port 8001`.
- O front aponta `API_URL` para `http://localhost:8001` (padrão em `env.ts` e no `.env.example`).
- O load balancer do Docker publica a API na 8001 em vez da 8000.
- README, CLAUDE.md e `multi-escola.md` citam a porta nova.

## Por quê
A porta 8000 é usada pela API de outro projeto na mesma máquina (ic-grifo). Com as duas na 8000, o uvicorn do ai-teacher falhava (`WinError 10013`) e o `concurrently -k` derrubava worker e front junto.

## Arquivos principais
- `package.json`
- `frontend/src/env.ts`
- `frontend/.env.example`
- `infra/docker-compose.yml`
- `docs/arquitetura/multi-escola.md`
