# Área do admin da escola: membros, convites e disciplinas

**Mensagem do commit:** `feat(front): membros, convites e disciplinas da escola`

## O que mudou
- `/escola/membros`: lista com filtro por papel e situação, desativar com confirmação (histórico mantido) e reativar (UC-08, RF-16).
- `/escola/convites`: convite de professores e alunos por e-mail, um a um ou em lista colada, com resultado por e-mail (enviado, já é membro, convite pendente, inválido) e lista de convites com status e reenvio (UC-08, RF-11, RF-12).
- `/escola/disciplinas`: lista com filtro de arquivadas, criar, arquivar e desarquivar; ao criar, mostra código e senha iniciais uma única vez (UC-09, RF-13, RN-16).
- `/escola/disciplinas/[id]`: edição dos dados e atribuição/remoção de professores entre os membros com papel professor (UC-09, RF-13, RF-14). Disciplina arquivada fica somente leitura (RN-11).
- `/painel`: StatCards (membros ativos, convites pendentes, disciplinas ativas) calculados das listas da API, e atalhos para as três telas.
- Novos `Selecao` e `AreaTexto` em `ui/`, hooks `use-membros`, `use-convites` e `use-disciplinas-admin`, helper `lerDaApi` para a carga inicial e seção própria na rota `/design`.

## Por quê
O admin da escola precisa gerir pessoas e disciplinas sem sair do produto. As telas usam só os endpoints existentes e os tokens do design system, nos dois temas.

## Arquivos principais
- `frontend/src/componentes/escola/`
- `frontend/src/hooks/use-membros.svelte.ts`, `use-convites.svelte.ts`, `use-disciplinas-admin.svelte.ts`
- `frontend/src/routes/(admin)/`
- `frontend/src/lib/server/dados.ts`
- `frontend/src/componentes/design/vitrine-componentes.svelte`
