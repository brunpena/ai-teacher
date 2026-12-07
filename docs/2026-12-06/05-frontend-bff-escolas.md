# Frontend como BFF das escolas

**Mensagem do commit:** `Adiciona o BFF de escolas no frontend`

## O que mudou
- `hooks.server.ts` identifica a escola pelo subdomínio (`escolaDoHost` em `lib/escola.ts`).
- Proxy `routes/api/[...caminho]` repassa ao FastAPI a escola, o token do cookie, a `X-Internal-Key` e o IP, com a resposta em streaming.
- Variáveis em `src/env.ts` e `.env.example`.
- Pastas e aliases `#componentes`, `#hooks`, `#store` e `#tipos` no padrão do LineFlow.

## Por quê
O navegador fala só com o SvelteKit, que guarda o token em cookie e é o único com a chave interna para chamar a API.

## Arquivos principais
- `frontend/src/hooks.server.ts`
- `frontend/src/lib/escola.ts`
- `frontend/src/lib/server/api.ts`
- `frontend/src/routes/api/[...caminho]/+server.ts`
- `frontend/package.json`
