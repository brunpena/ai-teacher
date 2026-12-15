# Worker sobe junto no npm run dev

**Mensagem do commit:** `chore: sobe o worker junto no npm run dev`

## O que mudou
- Novo script `dev:worker` (`python -m arq app.worker.WorkerSettings`) e o `dev` passa a rodar API, worker e front.
- CLAUDE.md e README atualizados com os três processos.

## Por quê
Sem o worker, convites e e-mails (UC-06, UC-08) e o processamento de materiais (UC-22) ficavam parados na fila do Redis no ambiente local.

## Arquivos principais
- `package.json`
- `CLAUDE.md`
- `README.md`
