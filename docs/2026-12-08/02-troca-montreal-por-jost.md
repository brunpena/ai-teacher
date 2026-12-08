# Troca Montreal Serial por Jost

**Mensagem do commit:** `feat(front): troca Montreal Serial por Jost`

## O que mudou
- Instala `@fontsource-variable/jost` (self-hosted, nada carrega do Google) e importa no `routes/+layout.svelte`.
- Token `font-display` passa a ser `'Jost Variable', 'Jost', ui-sans-serif, system-ui, sans-serif`.
- DESIGN.md: seção 4 registra a troca e a seção 9 troca o `@font-face` da Montreal pela importação da Jost.
- CLAUDE.md e README da identidade citam a Jost no lugar da Montreal Serial.

## Por quê
Os arquivos da Montreal Serial não estão disponíveis. A Jost (licença OFL) deriva da Futura, como a Montreal, e tem a feature `tnum` para os números de KPI.

## Arquivos principais
- `frontend/src/routes/+layout.svelte`
- `frontend/src/lib/styles/tokens.css`
- `docs/design/DESIGN.md`
