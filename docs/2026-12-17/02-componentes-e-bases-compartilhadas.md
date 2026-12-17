# Componentes e bases compartilhadas

**Mensagem do commit:** `refactor: componentes, hooks e validadores compartilhados no front e no back`

## O que mudou
- Front, `componentes/ui/`: novos `MolduraCampo`, `MensagemErro`, `TileIcone`, `CabecalhoCard`, `CardLink` e `LinhaGerenciavel`, todos na rota `/design`.
- `Campo`, `Selecao`, `AreaTexto` e `CaixaMarcacao` usam a `MolduraCampo` (rótulo, dica, erro e `aria-describedby` num lugar só).
- `Modal` ganhou `acao` (rodapé "Cancelar" + ação): 9 modais deixaram de repetir o rodapé.
- `ListCard` ganhou `contagem` e título opcional; listas de membros, convites e disciplinas do admin usam `ListCard` + `LinhaGerenciavel`.
- `Abas` cobre também filtros (botões com `aria-pressed`), fundo `muted` e largura cheia: substitui os seletores feitos à mão no painel, na lista de alunos e na entrada por código.
- `StatCard`, `LinhaLista`, listas do superadmin e atalhos usam `TileIcone` e `CardLink`.
- Hooks de membros, convites, alunos, disciplinas do admin, acesso e tutor viraram classes com `$state` (sem getters) e usam `lib/executar.ts`.
- `lib/formatar.ts` entrou em `lib/formatadores.ts` (nomes que colidiam foram separados em `formatarData` e `formatarDiaMes`); `mensagemDoErro(e, padrao)`, `contar(n, singular, plural)` e `resumoDisciplina` substituem cópias locais.
- `lib/painel.ts` entrou em `lib/periodos.ts`: uma só constante `PERIODOS_PAINEL_DIAS`, que espelha o backend.
- Back: `app/database/repository.py` (`RepositorioBase` com sessão, `commit` e `rollback`) é a base dos 7 repositories.
- Back: `app/core/validadores.py` com os tipos `Texto`, `TextoOpcional`, `Email` e `EmailDigitado`, no lugar de 12 `field_validator` repetidos nos schemas de auth, escolas, disciplinas e materiais.
- Back: `hash_ficticio()` em `core/security.py` substitui as duas cópias de auth e disciplinas.
- `docs/arquitetura/frontend.md` e `backend.md` mostram o novo formato de hook, repository e schema e listam as peças compartilhadas.

## Por quê
O mesmo markup e a mesma lógica estavam copiados em vários componentes, hooks e schemas. Com as peças compartilhadas, uma mudança de visual, de acessibilidade ou de validação passa a valer em todos os usos de uma vez, e cada arquivo fica menor.

## Arquivos principais
- `frontend/src/componentes/ui/moldura-campo.svelte`
- `frontend/src/componentes/ui/modal.svelte`
- `frontend/src/componentes/ui/abas.svelte`
- `frontend/src/lib/formatadores.ts`
- `frontend/src/lib/executar.ts`
- `backend/app/core/validadores.py`
- `backend/app/database/repository.py`
