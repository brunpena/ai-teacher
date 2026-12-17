# DESIGN.md — aivo (ai-teacher)
 
> **Duas fontes, papéis diferentes:**
> - **Identidade visual (cores, tipografia, logo, ícone ✦, gradiente):** pasta de identidade visual do repositório → `docs/identidade-visual/styleboard.png`. Ela é a fonte da verdade de marca.
> - **Layout e "cara de tecnologia clean":** `docs/design/reference.png` (dashboard com cards de KPI, gráfico de barras e donut). Use **só a estrutura, espaçamento, formas e hierarquia**. **Não use as cores da imagem de referência** (verde-sálvia, preto, bege).
>
> Toda tela nova ou refatorada DEVE seguir este documento. **Como construir** componentes e ícones (organização, peso, ícones próprios, orientação no mobile): [COMPONENTES.md](COMPONENTES.md).
 
---
 
## 1. Conceito
 
**"Aprender com quem entende."** — interface clara, calma e confiável, com a energia da marca aivo aparecendo em pontos certos.
 
- Base do app: **tema claro** (lavanda bem suave + cards brancos), com o layout limpo da referência.
- Energia de marca: **Electric Blue / Violet** como cor de ação e dado, **Lime** como destaque de conquista e CTA, **Deep Plum** como tinta (texto e elementos escuros).
- Gradiente de marca e o motivo ✦ aparecem com parcimônia (login, onboarding, estado vazio, card de destaque). Nunca em todos os cards.
- Tema escuro existe e reproduz a identidade original (fundo Deep Plum).
 
O que NÃO fazer: preto puro (use Deep Plum), lime como cor de texto sobre fundo claro, mais de um acento forte por card, gradiente em fundo de tela inteira no tema claro, sombras pesadas.
 
---
 
## 2. Paleta da marca (não alterar)
 
| Nome | Hex |
|---|---|
| Electric Blue | `#2929FF` |
| Violet | `#615CFF` |
| Lavender | `#C3B5FF` |
| Lime | `#B6BD00` |
| Deep Plum | `#171322` |
| White | `#FFFFFF` |
 
Gradiente de marca: `linear-gradient(135deg, #2929FF 0%, #615CFF 55%, #C3B5FF 100%)`.
 
---
 
## 3. Tokens semânticos
 
Os componentes usam **somente tokens semânticos**, nunca hex soltos. Cada token tem valor no tema claro (padrão) e no escuro.
 
### 3.1 Superfícies e texto
 
| Token | Claro | Escuro | Uso |
|---|---|---|---|
| `canvas` | `#EFEEF6` | `#0D0A16` | Fundo da aplicação |
| `surface` | `#F7F6FB` | `#13101D` | Moldura arredondada que envolve sidebar + conteúdo |
| `card` | `#FFFFFF` | `#1B1728` | Cards |
| `card-raised` | `#FFFFFF` | `#221D33` | Popover, dropdown, tooltip claro |
| `line` | `#E6E3F0` | `#2C2640` | Bordas hairline e divisores |
| `muted` | `#F1EFF8` | `#241F35` | Inputs, chips, barras inativas, fundo de ícone neutro |
| `ink` | `#171322` | `#FFFFFF` | Texto principal |
| `ink-2` | `#5C5870` | `#B4AFC7` | Texto secundário, labels |
| `ink-3` | `#9893AB` | `#7A7490` | Placeholder, eixo de gráfico, meta |
 
### 3.2 Ação e marca
 
| Token | Claro | Escuro | Uso |
|---|---|---|---|
| `primary` | `#2929FF` | `#615CFF` | Links, foco, botão de enviar, dado principal, seleção |
| `primary-hover` | `#1F1FD6` | `#7773FF` | Hover do primary |
| `primary-soft` | `#ECEBFF` | `#26224A` | Fundo de ícone tintado, item selecionado, badge informativo |
| `primary-soft-ink` | `#2121C9` | `#C3B5FF` | Texto sobre `primary-soft` |
| `primary-ink` | `#FFFFFF` | `#FFFFFF` | Texto e ícone sobre `primary` (botão enviar, check marcado) |
| `accent` | `#B6BD00` | `#B6BD00` | CTA principal (fundo), conquistas, destaques pontuais |
| `accent-hover` | `#A3A900` | `#C6CD1A` | Hover do CTA lime |
| `accent-ink` | `#171322` | `#171322` | Texto **sobre** lime (sempre Deep Plum) |
| `accent-soft` | `#F4F6D6` | `#2A2C12` | Badge de crescimento positivo, toast de sucesso |
| `accent-soft-ink` | `#5A5E00` | `#D7DC5C` | Texto sobre `accent-soft` |
| `strong` | `#171322` | `#FFFFFF` | Item ativo da sidebar, bolha do aluno (fundo) |
| `strong-ink` | `#FFFFFF` | `#171322` | Ícone/texto sobre `strong` |
| `lavender-soft` | `#F3F0FF` | `#2A2440` | Ícone tintado alternativo, card da resposta da IA |
| `danger` | `#E5484D` | `#FF6369` | Erro, ponto de notificação, fundo do botão de perigo |
| `danger-ink` | `#171322` | `#171322` | Texto **sobre** `danger` (Deep Plum: branco não passa AA) |
 
### 3.3 Gráficos (ordem fixa)
 
| Token | Claro | Escuro |
|---|---|---|
| `chart-1` | `#2929FF` | `#615CFF` |
| `chart-2` | `#615CFF` | `#8F8BFF` |
| `chart-3` | `#C3B5FF` | `#C3B5FF` |
| `chart-4` | `#B6BD00` | `#B6BD00` |
| `chart-base` (barras inativas) | `#E4E1F0` | `#2C2640` |
| `chart-grid` | `#ECEAF4` | `#241F35` |
 
### 3.4 Avatar do tutor (livro)

Cores próprias do livro da seção 7.2, tiradas da paleta da marca. Só o componente `avatar-livro` usa.

| Token | Claro | Escuro | Uso |
|---|---|---|---|
| `livro-capa` | `#2929FF` | `#2929FF` | Capa e base do livro aberto, estrela da página |
| `livro-lombada` | `#615CFF` | `#615CFF` | Contracapa vista de lado (livro fechado) |
| `livro-pagina` | `#FFFFFF` | `#FFFFFF` | Páginas, reflexo da capa |
| `livro-pagina-borda` | `#C3B5FF` | `#C3B5FF` | Contorno, espessura e dobra das páginas |
| `livro-estrela` | `#C3B5FF` | `#C3B5FF` | ✦ da capa |
| `livro-brilho` | `#615CFF` | `#C3B5FF` | Halo, faíscas e anel |

### 3.5 Regras de contraste (obrigatórias)
 
- Lime **nunca** é cor de texto nem de ícone sobre fundo claro. Lime é **fundo**, com texto `accent-ink` (Deep Plum).
- Lavender **nunca** é texto sobre branco. Use como fundo, borda ou segmento de gráfico.
- Texto de corpo sempre `ink`/`ink-2`; `ink-3` só para meta, placeholder e eixos.
- Foco visível: `ring-2 ring-primary ring-offset-2 ring-offset-card`.
 
---
 
## 4. Tipografia
 
- Montreal Serial substituída por Jost (Google Fonts, licença OFL), derivada da Futura como a Montreal.
- **Títulos, números de KPI, logo e saudação:** Jost **Bold** (`font-display`), self-hosted via `@fontsource-variable/jost`, importada no `routes/+layout.svelte` (seção 9). A Jost tem `tnum`: números com `tabular-nums`.
- **Corpo e UI:** **Inter** (`@fontsource-variable/inter`).
- Escala:
  - Saudação da página: 30–32px, Bold, tracking -0.02em ("Olá, Bruno!")
  - Subtítulo da página: 14px, `ink-2`
  - Título de card: 15px, weight 500–600, `ink`
  - Número KPI: 30px, Bold, `tabular-nums`, tracking -0.02em
  - Meta/legenda: 12px, `ink-2` ou `ink-3`
- Ênfase de marca em títulos grandes (hero, onboarding): uma palavra-chave pode ganhar cor de destaque. Exemplo do estilo "Aprender com quem **entende.**": no tema escuro a palavra vai em lime; no tema claro, vai em `primary` (lime em texto não passa contraste).
 
---
 
## 5. Forma, espaço e profundidade
 
- Raio: moldura `32px` · card `22px` · ícone tintado/input `12–14px` · botões, badges e chips em pílula (`9999px`).
- Grid de 4px. Padding de card `20–24px`. Gap entre cards `16–20px`.
- Sombra (tema claro): `0 1px 2px rgb(23 19 34 / 0.04), 0 8px 24px -12px rgb(23 19 34 / 0.10)`. No tema escuro, sem sombra: só borda `line`.
- Borda `1px solid line` em todos os cards.
- Layout "app dentro de moldura": `canvas` ao fundo e uma `surface` arredondada com margem de 12–16px contendo tudo.
 
## 6. Movimento
 
- Transições de 150–200ms, `ease-out`. Hover de card: sombra um pouco maior, nunca escala acima de 1.01.
- Barras e donut animam na entrada (600ms). O ✦ pode pulsar levemente enquanto a IA está "pensando".
- Respeitar `prefers-reduced-motion`.
 
---
 
## 7. Componentes (layout da referência + identidade aivo)
 
**AppShell** — `canvas` + moldura `surface` com raio 32px.
 
**IconRail (sidebar)**
- ~72px, só ícones, dentro de uma pílula vertical `card` com borda `line`.
- Topo: símbolo aivo (o "A" com ✦) em tile de 40px com o gradiente de marca.
- Item ativo: quadrado arredondado com fundo `strong` (Deep Plum) e ícone branco. Inativo: ícone `ink-2`; hover com fundo `muted`.
- Embaixo: ajuda, configurações, avatar redondo e logout separado por divisor.
- Só do `md` (768px) para cima. No mobile a navegação é a **bolinha + gaveta lateral** (seção 7.1 e [MOBILE.md](MOBILE.md)).
 
**PageHeader**
- Esquerda: saudação grande (Jost Bold) + subtítulo.
- Direita: busca em pílula (`card`, borda `line`, placeholder `ink-3`) com **botão circular `primary`** e ícone de lupa branco (igual ao botão de enviar da identidade). Depois vêm os botões de ícone circulares (tema claro/escuro, notificações com ponto `danger`).
 
**StatCard (KPI)**
- Linha 1: ícone em tile tintado (`primary-soft`, `lavender-soft` ou `accent-soft`, alternando) + título + botão "…" discreto.
- Linha 2: número grande + badge pílula `accent-soft`/`accent-soft-ink` ("↗ 6,8%") para crescimento; para queda, `muted`/`ink-2` (não vermelho, a não ser em caso de erro) + meta `ink-3`.
 
**BarChartCard**
- Título + subtítulo; select em pílula ("Semanal ▾") à direita.
- Barras largas com topo arredondado (8–10px) em `chart-base`; a barra em foco em `chart-1` **com hachura diagonal** (`.bar-hatch`).
- Grid tracejado `chart-grid`; eixos `ink-3` 11px.
- Tooltip em pílula com fundo `strong` e texto `strong-ink`.
 
**DonutCard**
- Donut aberto (arco de ~270°), espesso, com segmentos `chart-1`…`chart-4`; valor central em `ink`; legenda com pontos de 8px.
- "Ver detalhes" em pílula `muted`.
 
**ListCard** — linhas de 56px, divisor `line`, sem zebra, "Ver tudo" em pílula `muted`. Toda linha de 56px com ícone, título e descrição usa a `LinhaLista` (`ui/linha-lista.svelte`): `fim` para o que fica à direita e `abaixo` para o que no celular desce para baixo do nome.

**CabecalhoCard** (`ui/cabecalho-card.svelte`) — título de card (15px, semibold) com subtítulo `ink-2` de 12px e as ações à direita, que descem quando não cabem. Todo card com título usa este cabeçalho, inclusive `ListCard`, `BarChartCard` e `DonutCard`; o `StatCard` tem o seu, com o ícone.

**Abas** (`ui/abas.svelte`) — pílulas em faixa; quando não cabem, rolam na horizontal e a aba aberta vem para dentro da tela. Com `bordaABorda`, a faixa vai de borda a borda no mobile.

**ListaFiltrada** (`ui/lista-filtrada.svelte`) — listas de gestão com filtro (membros, convites, disciplinas do admin): filtros em cima, `EstadoVazio` quando nada sobra e, com itens, card com o total (`aria-live`) e linhas com divisor `line` que empilham no mobile (dados em cima, ações embaixo). Lista nova desse tipo usa este componente.
 
**Botões** (iguais à identidade)
- **Primário:** fundo `accent` (lime), texto `accent-ink`, pílula, seta → opcional.
- **Secundário:** transparente, borda `ink` (claro) / branca (escuro), texto `ink`, pílula.
- **Ação de produto** (enviar, buscar, confirmar dentro de formulário): `primary` com texto branco.
- **Ghost:** texto `ink-2`, hover com fundo `muted`.
- **Perigo:** fundo `danger`, texto `danger-ink` (Deep Plum), pílula. Só na confirmação final de uma ação que apaga ou desativa (dentro do modal); o botão que abre o modal continua secundário.
- Ícone-botão: círculo de 40px.

**ModalConfirmacao** (`ui/modal-confirmacao.svelte`) — toda confirmação de ação que apaga, remove ou desativa usa este modal: título com pergunta, descrição do efeito, "Cancelar" ghost e a confirmação em **Perigo**. Não monte o rodapé à mão com `Modal`.
 
**Toast** — card com borda `line`, check em quadrado `accent` com ícone `accent-ink`, texto `ink`, X `ink-3` ("Tutor criado com sucesso!").
 
**Chat com o tutor**
- Conversa dentro de um card branco grande (do `md` para cima; no mobile, tela cheia sem card, ver [MOBILE.md](MOBILE.md)).
- Bolha do aluno: fundo `strong`, texto `strong-ink`, avatar à esquerda.
- Resposta da IA: fundo `lavender-soft`, borda `line`, avatar = o livro (seção 7.2).
- **Chip de fonte:** card pequeno com ícone de documento, "Fonte: Aula 3 — Lógica de Programação", borda `line`, clicável.
- Indicador de digitação: três pontos `primary` em pílula `primary-soft`.
- Input em pílula `muted` + botão circular `primary` com ícone de enviar. No mobile o input fica preso embaixo, em pílula `card` com `shadow-card`.
 
### 7.1 Navegação mobile (abaixo de `md`)

Detalhes, medidas e animações em [MOBILE.md](MOBILE.md). Resumo:

- **Tela cheia:** sem moldura `surface`; fundo `canvas` de borda a borda, conteúdo numa coluna centralizada de até 680px.
- **Barra superior flutuante** (56px, `canvas` 80% + blur, divisor `line` ao rolar): à esquerda a **bolinha** (círculo de 44px, `card`, borda `line`, `shadow-card`, ícone de menu `ink`); no centro o título da página (aparece ao rolar, ou fixo no chat); à direita a ação da página (ex.: nova conversa).
- **Gaveta lateral** (`<dialog>`, `card-raised`, largura `min(85vw, 320px)`, raio `22px` à direita): marca, itens do papel (linhas de 48px, ativo `strong`/`strong-ink`), a seção emprestada pela página (conversas do chat) e, no rodapé, conta, tema e sair. Entra pela esquerda em 280ms (`cubic-bezier(0.32, 0.72, 0, 1)`), fecha em 220ms; fundo `ink` a 40%. Fecha pelo ✕, toque no fundo, Esc/voltar, arrasto para a esquerda ou ao navegar. Toda gaveta lateral usa a `Gaveta` (`ui/gaveta.svelte`): a de navegação e a de conversas do chat no tablet.
- **Modais** viram folhas que sobem de baixo, com alça `line`.

### 7.2 Avatar do tutor (livro)

O tutor aparece como um livro com o ✦ da marca (`componentes/chat/avatar-livro.svelte`, esquema em `docs/design/image.png`). SVG próprio, cores só dos tokens `livro-*` (seção 3.4).

| Estado | Visual | Quando |
|---|---|---|
| `inativo` | Livro fechado, capa `livro-capa` com ✦ `livro-estrela` | Chat vazio ("aguardando sua pergunta") e resposta pronta |
| `processando` | Livro aberto, halo, faíscas pulsando, anel girando em volta, livro flutuando | Tutor buscando no material, antes do primeiro trecho da resposta |
| `respondendo` | Livro aberto com halo e faíscas paradas | Texto da resposta chegando |

- **Abertura:** a capa gira na lombada (200ms) e o livro aberto cresce a partir da base (300ms, `cubic-bezier(0.32, 0.72, 0, 1)`). **Fechamento:** a ordem inversa. O estado inicial aparece sem animação.
- Tamanhos: 32px na resposta do tutor, 64px no estado vazio do chat.
- Decorativo (`aria-hidden`): o estado já é dito em texto (indicador de digitação, `aria-busy`). Com `rotulo`, vira imagem com nome.
- Com `prefers-reduced-motion`, troca de estado sem animação e sem anel girando.

**Motivo ✦** — padrão de sparkles `chart-3` com opacidade de 30–50%, só em estados vazios, onboarding e no card de destaque. Sempre em SVG (`<Icone nome="marca" />` ou `<MotivoMarca />`), nunca o caractere ✦.

**Ícones** — conjunto próprio em `componentes/ui/icones.ts`, um ícone por conceito. Regras de desenho, nomes e o mapa de conceitos em [COMPONENTES.md](COMPONENTES.md), seção 4.
 
---
 
## 8. Aplicação no ai-teacher
 
| Referência | Professor | Aluno |
|---|---|---|
| Total Property | Tutores (sósias) ativos | Disciplinas |
| Number of Sales | Alunos ativos na semana | Perguntas feitas |
| Total Sales | Perguntas respondidas | Exercícios resolvidos |
| Report Sales (barras) | Perguntas por dia | Estudo por dia |
| Cost Breakdown (donut) | Tópicos com mais dúvidas | Domínio por tópico |
| Last Transaction | Últimas conversas | Conversas recentes |
| Maintenance Request | Materiais pendentes de indexação | Próximos conteúdos |
 
---
 
## 9. Implementação (SvelteKit + Tailwind v4)
 
```css
/* frontend/src/lib/styles/tokens.css (importado no routes/+layout.svelte) */
@import "tailwindcss";
@import "@fontsource-variable/inter";
 
@custom-variant dark (&:where(.dark, .dark *));
 
:root,
.light {
  --canvas: #EFEEF6;
  --surface: #F7F6FB;
  --card: #FFFFFF;
  --card-raised: #FFFFFF;
  --line: #E6E3F0;
  --muted: #F1EFF8;
  --ink: #171322;
  --ink-2: #5C5870;
  --ink-3: #9893AB;
 
  --primary: #2929FF;
  --primary-hover: #1F1FD6;
  --primary-soft: #ECEBFF;
  --primary-soft-ink: #2121C9;
  --primary-ink: #FFFFFF;
  --accent: #B6BD00;
  --accent-hover: #A3A900;
  --accent-ink: #171322;
  --accent-soft: #F4F6D6;
  --accent-soft-ink: #5A5E00;
  --strong: #171322;
  --strong-ink: #FFFFFF;
  --lavender-soft: #F3F0FF;
  --danger: #E5484D;
  --danger-ink: #171322;
 
  --chart-1: #2929FF;
  --chart-2: #615CFF;
  --chart-3: #C3B5FF;
  --chart-4: #B6BD00;
  --chart-base: #E4E1F0;
  --chart-grid: #ECEAF4;

  --livro-capa: #2929FF;
  --livro-lombada: #615CFF;
  --livro-pagina: #FFFFFF;
  --livro-pagina-borda: #C3B5FF;
  --livro-estrela: #C3B5FF;
  --livro-brilho: #615CFF;
 
  --shadow-card: 0 1px 2px rgb(23 19 34 / 0.04), 0 8px 24px -12px rgb(23 19 34 / 0.10);
  --shadow-card-hover: 0 2px 4px rgb(23 19 34 / 0.05), 0 16px 32px -12px rgb(23 19 34 / 0.14);
}
 
.dark {
  --canvas: #0D0A16;
  --surface: #13101D;
  --card: #1B1728;
  --card-raised: #221D33;
  --line: #2C2640;
  --muted: #241F35;
  --ink: #FFFFFF;
  --ink-2: #B4AFC7;
  --ink-3: #7A7490;
 
  --primary: #615CFF;
  --primary-hover: #7773FF;
  --primary-soft: #26224A;
  --primary-soft-ink: #C3B5FF;
  --primary-ink: #FFFFFF;
  --accent: #B6BD00;
  --accent-hover: #C6CD1A;
  --accent-ink: #171322;
  --accent-soft: #2A2C12;
  --accent-soft-ink: #D7DC5C;
  --strong: #FFFFFF;
  --strong-ink: #171322;
  --lavender-soft: #2A2440;
  --danger: #FF6369;
  --danger-ink: #171322;
 
  --chart-1: #615CFF;
  --chart-2: #8F8BFF;
  --chart-3: #C3B5FF;
  --chart-4: #B6BD00;
  --chart-base: #2C2640;
  --chart-grid: #241F35;

  --livro-capa: #2929FF;
  --livro-lombada: #615CFF;
  --livro-pagina: #FFFFFF;
  --livro-pagina-borda: #C3B5FF;
  --livro-estrela: #C3B5FF;
  --livro-brilho: #C3B5FF;
 
  --shadow-card: none;
  --shadow-card-hover: none;
}
 
@theme inline {
  --color-canvas: var(--canvas);
  --color-surface: var(--surface);
  --color-card: var(--card);
  --color-card-raised: var(--card-raised);
  --color-line: var(--line);
  --color-muted: var(--muted);
  --color-ink: var(--ink);
  --color-ink-2: var(--ink-2);
  --color-ink-3: var(--ink-3);
  --color-primary: var(--primary);
  --color-primary-hover: var(--primary-hover);
  --color-primary-soft: var(--primary-soft);
  --color-primary-soft-ink: var(--primary-soft-ink);
  --color-primary-ink: var(--primary-ink);
  --color-accent: var(--accent);
  --color-accent-hover: var(--accent-hover);
  --color-accent-ink: var(--accent-ink);
  --color-accent-soft: var(--accent-soft);
  --color-accent-soft-ink: var(--accent-soft-ink);
  --color-strong: var(--strong);
  --color-strong-ink: var(--strong-ink);
  --color-lavender-soft: var(--lavender-soft);
  --color-danger: var(--danger);
  --color-danger-ink: var(--danger-ink);
  --color-chart-1: var(--chart-1);
  --color-chart-2: var(--chart-2);
  --color-chart-3: var(--chart-3);
  --color-chart-4: var(--chart-4);
  --color-chart-base: var(--chart-base);
  --color-chart-grid: var(--chart-grid);
 
  --radius-shell: 32px;
  --radius-card: 22px;
  --radius-tile: 12px;
 
  --shadow-card: var(--shadow-card);
  --shadow-card-hover: var(--shadow-card-hover);
 
  --font-display: 'Jost Variable', 'Jost', ui-sans-serif, system-ui, sans-serif;
  --font-sans: var(--font-body), ui-sans-serif, system-ui, sans-serif;
}
 
/* utilitários de marca */
.bg-brand-gradient {
  background-image: linear-gradient(135deg, #2929FF 0%, #615CFF 55%, #C3B5FF 100%);
}
.bar-hatch {
  background-color: var(--chart-1);
  background-image: repeating-linear-gradient(
    135deg, rgb(255 255 255 / 0.22) 0 2px, transparent 2px 7px
  );
}
```
 
```ts
// Fontes self-hosted (nada carrega do servidor do Google)
// frontend/src/routes/+layout.svelte → títulos (font-display)
import '@fontsource-variable/jost';
// frontend/src/lib/styles/tokens.css → corpo (font-sans), com --font-body: "Inter Variable"
@import '@fontsource-variable/inter';
```
 
- Tailwind v4 entra pelo plugin `@tailwindcss/vite` em `frontend/vite.config.ts`.
- Componentes próprios em Svelte, em `frontend/src/componentes/ui/` (base) e `frontend/src/componentes/<feature>/`, usando só as classes dos tokens (`bg-card`, `text-ink`, `rounded-card`…).
- Os componentes de `ui/` juntam as classes base com o `class` de quem os chama usando `cn()` (`frontend/src/lib/classes.ts`, sobre o `tailwind-merge`): em conflito, a classe do chamador vence (`h-12` da base + `h-9` passado → `h-9`). Token novo de raio, sombra ou fonte precisa entrar também na configuração do `cn()`.
- Tema claro/escuro pela classe `.dark` no `<html>`: `frontend/src/store/store-tema.svelte.ts` guarda a escolha (padrão claro) e um script no `app.html` aplica a classe antes da pintura. A classe `.light` força o tema claro dentro de uma página escura.
- Gráficos em SVG próprio ou biblioteca Svelte, lendo as cores de `var(--chart-*)`.
- Logos e símbolo em SVG, vindos da pasta de identidade (copiar para `frontend/src/lib/assets/brand/`); nunca redesenhar.
- Rota `/design` (style guide interno) com os tokens dos dois temas, a tipografia e todos os componentes.
 
---
 
## 10. Checklist antes de dar uma tela como pronta
 
- [ ] Nenhuma cor da `reference.png` (verde, preto puro, bege) aparece
- [ ] Nenhum hex fora dos tokens
- [ ] Lime só como fundo, com texto Deep Plum
- [ ] Um acento forte por card no máximo
- [ ] Títulos e números em Jost Bold (`font-display`), com `tabular-nums` nos números
- [ ] Funciona e tem contraste AA no tema claro **e** no escuro
- [ ] Gradiente de marca e ✦ só onde a seção 7 permite
- [ ] Responsivo: no mobile o rail vira bolinha + gaveta (MOBILE.md), o conteúdo fica numa coluna centralizada e os cards empilham
 