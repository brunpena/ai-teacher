# Painel do superadmin: escolas e uso

**Mensagem do commit:** `feat(front): escolas e uso no painel do superadmin`

## O que mudou
- Tela `/escolas` (UC-06, RF-10): lista das escolas com subdomínio, situação do primeiro admin, data e status, e botão "Cadastrar escola" que abre um modal (nome, subdomínio e e-mail do admin).
- Erros de subdomínio em uso ou reservado aparecem no próprio campo; demais erros da API aparecem no topo do formulário. Sucesso mostra toast e atualiza a lista.
- Tela `/uso` (RNF-11): totais de tokens de IA, alunos ativos e tokens por aluno ativo, mais a lista de uso por escola, com seletor de período de 7 e 30 dias (`?dias=`).
- Componentes novos em `componentes/superadmin/` e seção "Painel do superadmin" na rota `/design`.
- Formatadores de número e data (pt-BR) em `lib/formatadores.ts` e constante dos períodos em `lib/periodos.ts`.

## Por quê
O superadmin precisa cadastrar escolas e acompanhar o uso de IA por escola (UC-06, RF-10 e RNF-11). As listas são lidas no servidor com `chamarApi`; o cadastro usa o conector `superadminApi`. Nenhuma tela mostra dados que identifiquem aluno (RN-08).

## Arquivos principais
- `frontend/src/routes/(superadmin)/escolas/+page.server.ts`
- `frontend/src/routes/(superadmin)/escolas/+page.svelte`
- `frontend/src/routes/(superadmin)/uso/+page.server.ts`
- `frontend/src/routes/(superadmin)/uso/+page.svelte`
- `frontend/src/componentes/superadmin/lista-escolas.svelte`
- `frontend/src/componentes/superadmin/modal-cadastrar-escola.svelte`
- `frontend/src/componentes/superadmin/resumo-uso.svelte`
- `frontend/src/componentes/superadmin/lista-uso-escolas.svelte`
- `frontend/src/lib/formatadores.ts`
- `frontend/src/lib/periodos.ts`
- `frontend/src/componentes/design/vitrine-componentes.svelte`
