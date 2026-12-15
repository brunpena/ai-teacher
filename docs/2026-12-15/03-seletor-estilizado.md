# Seletor com o visual do design system

**Mensagem do commit:** `feat(front): estiliza o seletor (Selecao)`

## O que mudou
- `Selecao` sem a seta do navegador: chevron próprio em `ink-2`, que fica `primary` com foco.
- Borda `line` no hover, estado desabilitado e lista aberta no tema da página (`scheme-light`/`scheme-dark`, opções em `card-raised`).
- Novo ícone `chevron-baixo`.

## Por quê
Os seletores de "Papel" e "Status" em /escola/convites (e os demais) usavam o visual padrão do navegador, fora do DESIGN.md, e a lista aberta ficava branca no tema escuro.

## Arquivos principais
- `frontend/src/componentes/ui/selecao.svelte`
- `frontend/src/componentes/ui/icones.ts`
