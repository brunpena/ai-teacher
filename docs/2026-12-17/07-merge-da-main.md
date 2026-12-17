# Merge da main no branch do backend

**Mensagem do commit:** `merge: main (refactor do front de 16/12) no feat/backend-fases-3-a-6`

## O que mudou
- Os dois refactors do front (16/12 na main e 17/12 no branch) foram juntados sem duplicar peças.
- Ficaram da main: `ListaFiltrada`, `useAcao`, `ModalConfirmacao`, `Gaveta`, `RodapeChat`, `lerDaApi`/`pedirApi`, `mensagemDoErro` em `lib/api-client.ts`, `LinhaLista` com `abaixo` e `Abas` com `bordaABorda`. As listas do admin (membros, convites, disciplinas, alunos) e os hooks delas vêm da main.
- Ficaram do branch: `MolduraCampo`, `MensagemErro`, `TileIcone`, `CardLink`, `MotivoMarca`, `Modal` com `acao`, `Abas` como filtro, ícones por conceito, cache da sessão e lista de professores numa chamada.
- `CabecalhoCard` (criado dos dois lados): um só, com `subtituloAoVivo` e `idTitulo`.
- Saem `lib/executar.ts` (o hook de acesso passa a usar `useAcao`), `LinhaGerenciavel`, a prop `contagem` do `ListCard`, `lib/painel.ts` (fica `lib/periodos.ts`) e `lib/server/materiais.ts` (fica `lib/acervo.ts`, com cache).
- Nomes de formatador da main: `formatarContagem`, `formatarDataAbreviada`; `formatarData` e `formatarDiaMes` aceitam também data pura `AAAA-MM-DD`.
- Rota `/design`: volta a seção "Acesso", perdida no refactor do branch.
- `docs/arquitetura/frontend.md` e `MOBILE.md` citam as peças que ficaram.

## Por quê
A main recebeu outro refactor do mesmo front enquanto este branch estava aberto. Juntar os dois sem cópias mantém uma peça por problema, como pedem o DESIGN.md e o `frontend.md`.

## Arquivos principais
- `frontend/src/componentes/ui/cabecalho-card.svelte`
- `frontend/src/componentes/ui/abas.svelte`
- `frontend/src/lib/formatadores.ts`
- `frontend/src/hooks/use-acesso-disciplina.svelte.ts`
- `docs/arquitetura/frontend.md`
