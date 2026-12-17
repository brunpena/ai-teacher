# Cabeçalho de card

**Mensagem do commit:** `Cria o CabecalhoCard e usa nos cards com título`

## O que mudou
- Novo `ui/cabecalho-card.svelte`: título de 15px, subtítulo `ink-2` e ações à direita, que descem quando não cabem; `nivel` (h2 ou h3) e `subtituloAoVivo` para o resumo anunciado ao leitor de tela.
- Passam a usá-lo: `ListCard`, `BarChartCard`, `DonutCard`, alunos da disciplina (RF-45), código e senha de acesso, novo convite e resultado do envio, professores da disciplina e dados da disciplina do admin.
- Exemplo na rota `/design` e parágrafo do `CabecalhoCard` no DESIGN.md (seção 7).

## Por quê
O mesmo título com subtítulo era montado à mão em cada card. As telas não mudam: as capturas de antes e depois na rota `/design` são iguais.

## Arquivos principais
- `frontend/src/componentes/ui/cabecalho-card.svelte`
- `frontend/src/componentes/ui/list-card.svelte`
- `frontend/src/componentes/dashboard/bar-chart-card.svelte`
- `frontend/src/componentes/dashboard/donut-card.svelte`
- `frontend/src/componentes/disciplinas/lista-alunos.svelte`
- `frontend/src/componentes/disciplinas/cartao-acesso.svelte`
- `frontend/src/componentes/escola/resultado-convites.svelte`
