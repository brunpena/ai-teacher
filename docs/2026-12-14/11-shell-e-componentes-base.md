# Shell, navegação por papel e componentes base

**Mensagem do commit:** `feat(front): shell, navegação por papel e componentes base`

## O que mudou
- Layout do app logado em `componentes/layout/`: `AppShell` (canvas + moldura surface), `IconRail` (vira bottom bar no mobile) e `PageHeader`.
- Componentes base em `componentes/ui/`: `Card`, `StatCard`, `ListCard` + `LinhaLista`, `Modal` (sobre `<dialog>`, foco preso e Esc), `Toast` + `ConteinerToasts`, `Badge`, `Abas`, `Carregando`.
- `store/store-toast.svelte.ts` (toasts de 4s) e ícones novos em `icones.ts`.
- `lib/navegacao.ts` ganhou os itens do rail por papel e o item `/conta`.
- `+layout.svelte` em `(aluno)`, `(professor)`, `(admin)` e `(superadmin)` ligando o shell; `EmConstrucao` agora é só o conteúdo (PageHeader + estado vazio).
- Esqueleto de rotas: abas da disciplina do professor (`painel`, `materiais`, `tutor`, `testar`, `acesso`), disciplina do aluno, `escola/membros|convites|disciplinas` e `uso`.
- Vitrine `/design` com todos os componentes novos nos dois temas.

## Por quê
As telas das próximas fases precisam de uma base visual única (shell, navegação por papel e peças reutilizáveis) para serem construídas em paralelo sem refazer layout.

## Arquivos principais
- `frontend/src/componentes/layout/`
- `frontend/src/componentes/ui/`
- `frontend/src/lib/navegacao.ts`
- `frontend/src/store/store-toast.svelte.ts`
- `frontend/src/routes/(aluno|professor|admin|superadmin)/+layout.svelte`
- `frontend/src/componentes/design/vitrine-componentes.svelte`
