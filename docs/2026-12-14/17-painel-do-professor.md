# Disciplinas e painel do professor

**Mensagem do commit:** `feat(front): disciplinas e painel do professor`

## O que mudou
- `/disciplinas`: cards das disciplinas do professor (nome, código, período, status do tutor) com link para `/disciplinas/[id]`, e estado vazio (UC-16).
- `/disciplinas/[id]/painel`: StatCards (alunos ativos, perguntas, respostas sem fonte, avaliações), perguntas por dia, assuntos mais perguntados, perguntas sem fonte e respostas avaliadas como não úteis (RF-38, RF-39).
- Seletor de período (7 e 30 dias) via `?dias=`, espelhando `PERIODOS_PAINEL_DIAS`.
- Novos componentes `BarChartCard` (barra em foco com hachura, tooltip em pílula `strong`) e `DonutCard` (arco de 270°), em SVG próprio, com animação que respeita reduced-motion, resumo em `aria-label` e tabela oculta.
- Seção "Gráficos do painel" na rota `/design`.
- Nada no painel identifica o aluno (RN-08): os tipos da API já não trazem esses dados.

## Por quê
Entrega a área do professor da fase de front: ver as disciplinas e acompanhar as dúvidas da turma de forma agregada.

## Arquivos principais
- `frontend/src/componentes/dashboard/bar-chart-card.svelte`
- `frontend/src/componentes/dashboard/donut-card.svelte`
- `frontend/src/routes/(professor)/disciplinas/+page.svelte`
- `frontend/src/routes/(professor)/disciplinas/[id]/painel/+page.svelte`
- `frontend/src/lib/formatar.ts`, `frontend/src/lib/painel.ts`
