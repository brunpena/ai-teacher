# Configuração do tutor, acesso e alunos da disciplina

**Mensagem do commit:** `feat(front): configuração do tutor, acesso e alunos da disciplina`

## O que mudou
- Página `Tutor` da disciplina: nome, instruções de estilo, nível de ajuda (dica, guiado, completo, com explicação de cada) e bloqueio de listas e provas; aviso quando o tutor não está liberado por falta de material (UC-12, RF-19, RF-20, RN-10).
- Página `Acesso e alunos`: código sempre visível com botão copiar, gerar senha (aparece uma única vez, com aviso e botão copiar), abrir/fechar novas entradas (UC-10, RF-15, RN-16).
- Lista de alunos com filtro ativos/removidos, remover com confirmação e readmitir (RF-45, UC-24 do lado do professor).
- Componentes reutilizáveis em `componentes/disciplinas/` (recebem `disciplinaId`) e hooks `use-tutor-disciplina`, `use-acesso-disciplina` e `use-alunos-disciplina`.
- Carga inicial com `+page.server.ts` e `chamarApi`; seção nova na rota `/design`.

## Por quê
Completa a área do professor dentro da disciplina. Os componentes recebem o id por prop para a área do admin reaproveitar o acesso e os alunos. Os limites de tamanho continuam no backend, que devolve o erro mostrado no campo.

## Arquivos principais
- `frontend/src/componentes/disciplinas/formulario-tutor.svelte`
- `frontend/src/componentes/disciplinas/cartao-acesso.svelte`
- `frontend/src/componentes/disciplinas/lista-alunos.svelte`
- `frontend/src/hooks/use-tutor-disciplina.svelte.ts`
- `frontend/src/hooks/use-acesso-disciplina.svelte.ts`
- `frontend/src/hooks/use-alunos-disciplina.svelte.ts`
- `frontend/src/routes/(professor)/disciplinas/[id]/tutor/`
- `frontend/src/routes/(professor)/disciplinas/[id]/acesso/`
