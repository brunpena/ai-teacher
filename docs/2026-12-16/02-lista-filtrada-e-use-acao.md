# Lista filtrada do admin e useAcao nos hooks

**Mensagem do commit:** `refactor(front): ListaFiltrada nas listas do admin e useAcao nos hooks de ação`

## O que mudou
- Novo `ui/lista-filtrada.svelte`: filtros, estado vazio, contador e linhas que empilham no mobile. As listas de membros, convites e disciplinas do admin (UC-08, UC-09) passam a usá-lo e só descrevem o conteúdo da linha.
- Novo `formatarContagem` em `lib/formatadores.ts` ("1 membro", "3 membros").
- Novo `hooks/use-acao.svelte.ts`: estado de ocupado, toast de sucesso e tratamento de erro de uma ação de tela. `useMembros`, `useConvites`, `useDisciplinasAdmin`, `useDisciplinaAdmin` e `useAlunosDisciplina` passam a usá-lo, sem mudar o que expõem para as telas.
- Corrige o espaço que faltava em "Ana Souza (você)" na lista de membros.
- `DESIGN.md`, `docs/arquitetura/frontend.md` e a rota `/design` citam os novos componentes.

## Por quê
As três listas repetiam o mesmo esqueleto e os cinco hooks repetiam o mesmo bloco de ocupado, try/catch e toast. Com uma base só, uma lista ou ação nova segue o mesmo comportamento sem copiar código.

## Arquivos principais
- `frontend/src/componentes/ui/lista-filtrada.svelte`
- `frontend/src/hooks/use-acao.svelte.ts`
- `frontend/src/componentes/escola/lista-membros.svelte`
- `frontend/src/componentes/escola/lista-convites.svelte`
- `frontend/src/componentes/escola/lista-disciplinas-admin.svelte`
- `frontend/src/hooks/use-disciplinas-admin.svelte.ts`
