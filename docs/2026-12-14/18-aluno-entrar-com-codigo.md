# Disciplinas do aluno e entrada com código e senha

**Mensagem do commit:** `feat(front): disciplinas do aluno e entrada com código e senha`

## O que mudou
- `/minhas-disciplinas` lista as disciplinas do aluno em cards (nome, professor, período), com estado vazio e botão "Entrar em uma disciplina" (UC-17, RF-28).
- Modal para o aluno logado entrar em outra disciplina com código e senha, mostrando os erros da API: código inválido, entradas fechadas e limite de tentativas (UC-24, RF-44).
- Nova página pública `/entrar`: quem já tem conta confirma com a senha; quem não tem cria a conta no mesmo passo, e depois vai para a disciplina (UC-24, RF-01, RF-44).
- `lib/server/auth.ts` ganha `entrarPorCodigo` (grava os cookies httpOnly como o login); novo `lib/server/disciplinas.ts`.
- Link "Tem um código de disciplina?" na tela de login; seção "Área do aluno" em `/design`.

## Por quê
O aluno precisa chegar às suas disciplinas e entrar nelas com o código do professor (RN-01: a API segue isolando por escola). Os tokens ficam só em cookies httpOnly: o front fala com a API pelo servidor.

## Arquivos principais
- `frontend/src/routes/(auth)/entrar/`
- `frontend/src/routes/(aluno)/minhas-disciplinas/+page.svelte` e `+page.server.ts`
- `frontend/src/componentes/aluno/` e `frontend/src/componentes/auth/formulario-entrar-codigo.svelte`
- `frontend/src/lib/server/auth.ts` e `frontend/src/lib/server/disciplinas.ts`
