# Acesso e alunos na disciplina do admin

**Mensagem do commit:** `feat(front): acesso e alunos na disciplina do admin`

## O que mudou
- Página de detalhe da disciplina do admin ganha a seção "Acesso e alunos", abaixo de dados e professores.
- A seção reaproveita `CartaoAcesso` (código, senha, entradas) e `ListaAlunos` (ativos, removidos, remover e readmitir).
- A carga da rota passa a buscar `/disciplinas/{id}/acesso` e `/disciplinas/{id}/alunos` em paralelo, com o mesmo `lerDaApi`.

## Por quê
RF-15 e RF-45 dizem que o professor e o admin podem ver o código, trocar a senha, ver a lista de alunos, remover alunos e fechar entradas. A área do admin ainda não expunha isso, e o backend já libera `disciplina:acesso` e `matricula:gerenciar` para o papel admin.

## Arquivos principais
- `frontend/src/routes/(admin)/escola/disciplinas/[id]/+page.server.ts`
- `frontend/src/routes/(admin)/escola/disciplinas/[id]/+page.svelte`
