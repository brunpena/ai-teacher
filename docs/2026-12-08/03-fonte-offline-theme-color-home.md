# Fonte, offline, theme-color e redirecionamento da home

**Mensagem do commit:** `fix(front): fonte, offline, theme-color e redirecionamento da home`

## O que mudou
- `offline.html` refeito no tema claro da identidade, com o escuro em `prefers-color-scheme: dark` e cada hex comentado com o token de origem.
- `app.html` ganha duas metas `theme-color` (canvas claro e canvas escuro); o manifest usa o canvas claro.
- Página de boas-vindas removida; `routes/+page.server.ts` redireciona pelo papel do cookie `aivo_access` (sem sessão → `/login`).
- Placeholders criados: `/login`, `/minhas-disciplinas`, `/disciplinas` e `/painel`, com os componentes `EmConstrucao` e `EstadoVazio` (este último na rota `/design`).

## Por quê
Alinhar ao DESIGN.md o que ainda usava o tema escuro antigo e dar à home um destino por papel enquanto a autenticação não existe.

## Arquivos principais
- `frontend/static/offline.html`
- `frontend/src/routes/+page.server.ts`
- `frontend/src/lib/server/sessao.ts`
- `frontend/src/componentes/ui/em-construcao.svelte`
- `frontend/src/componentes/ui/estado-vazio.svelte`
