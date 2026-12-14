# Tipos e conectores da API

**Mensagem do commit:** `feat(front): tipos de domínio, cliente da API e conectores por módulo`

## O que mudou
- `lib/api-client.ts`: cliente `fetch` para `/api` (mesmo domínio), com `get`, `post`, `put`, `patch`, `delete` e a classe `ErroApi` (`status`, `mensagem`, `codigo`, `dados`).
- `tipos/`: um arquivo por módulo do backend (`auth`, `disciplinas`, `materiais`, `chat`, `estatisticas`, `escolas`, `superadmin`), reexportados em `tipos/index.ts`. `tipos/auth.ts` foi completado sem alterar o que já existia.
- `lib/api/`: um conector por módulo (`authApi`, `disciplinasApi`, `materiaisApi`, `chatApi`, `estatisticasApi`, `escolasApi`, `superadminApi`), reexportados em `lib/api/index.ts`.
- O chat expõe só `urlMensagens`, porque o POST de mensagem responde em SSE. Os endpoints de auth que mexem em cookies (`login`, `refresh`, `logout`, `convites/aceitar`, `disciplina/*`) têm tipos, mas não conector no navegador.

## Por quê
A Fase 1B precisa de uma camada de dados tipada antes das telas: os hooks e páginas chamam `lib/api/` e recebem `ErroApi` com a mensagem do backend. Cobre os contratos de UC-01, UC-03, UC-06, UC-08 a UC-10, UC-12, UC-13, UC-14, UC-16, UC-19 e UC-24, além de RF-05, RF-11 a RF-16, RF-22, RF-45 e RNF-11.

## Arquivos principais
- `frontend/src/lib/api-client.ts`
- `frontend/src/lib/api/` (`auth.ts`, `disciplinas.ts`, `materiais.ts`, `chat.ts`, `estatisticas.ts`, `escolas.ts`, `superadmin.ts`, `index.ts`)
- `frontend/src/tipos/` (`auth.ts`, `disciplinas.ts`, `materiais.ts`, `chat.ts`, `estatisticas.ts`, `escolas.ts`, `superadmin.ts`, `index.ts`)
