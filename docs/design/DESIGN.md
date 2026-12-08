# DESIGN.md — aivo (ai-teacher)
 
> **Duas fontes, papéis diferentes:**
> - **Identidade visual (cores, tipografia, logo, ícone ✦, gradiente):** pasta de identidade visual do repositório → `docs/identidade-visual/styleboard.png`. Ela é a fonte da verdade de marca.
> - **Layout e "cara de tecnologia clean":** `docs/design/reference.png` (dashboard com cards de KPI, gráfico de barras e donut). Use **só a estrutura, espaçamento, formas e hierarquia**. **Não use as cores da imagem de referência** (verde-sálvia, preto, bege).
>
> Toda tela nova ou refatorada DEVE seguir este documento.
 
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
| `accent` | `#B6BD00` | `#B6BD00` | CTA principal (fundo), conquistas, destaques pontuais |
| `accent-hover` | `#A3A900` | `#C6CD1A` | Hover do CTA lime |
| `accent-ink` | `#171322` | `#171322` | Texto **sobre** lime (sempre Deep Plum) |
| `accent-soft` | `#F4F6D6` | `#2A2C12` | Badge de crescimento positivo, toast de sucesso |
| `accent-soft-ink` | `#5A5E00` | `#D7DC5C` | Texto sobre `accent-soft` |
| `strong` | `#171322` | `#FFFFFF` | Item ativo da sidebar, bolha do aluno (fundo) |
| `strong-ink` | `#FFFFFF` | `#171322` | Ícone/texto sobre `strong` |
| `lavender-soft` | `#F3F0FF` | `#2A2440` | Ícone tintado alternativo, card da resposta da IA |
| `danger` | `#E5484D` | `#FF6369` | Erro, ponto de notificação |
 
### 3.3 Gráficos (ordem fixa)
 
| Token | Claro | Escuro |
|---|---|---|
| `chart-1` | `#2929FF` | `#615CFF` |
| `chart-2` | `#615CFF` | `#8F8BFF` |
| `chart-3` | `#C3B5FF` | `#C3B5FF` |
| `chart-4` | `#B6BD00` | `#B6BD00` |
| `chart-base` (barras inativas) | `#E4E1F0` | `#2C2640` |
| `chart-grid` | `#ECEAF4` | `#241F35` |
 
### 3.4 Regras de contraste (obrigatórias)
 
- Lime **nunca** é cor de texto nem de ícone sobre fundo claro. Lime é **fundo**, com texto `accent-ink` (Deep Plum).
- Lavender **nunca** é texto sobre branco. Use como fundo, borda ou segmento de gráfico.
- Texto de corpo sempre `ink`/`ink-2`; `ink-3` só para meta, placeholder e eixos.
- Foco visível: `ring-2 ring-primary ring-offset-2 ring-offset-card`.
 
---
 
## 4. Tipografia
 
- **Títulos, números de KPI, logo e saudação:** Montreal Serial **Bold**, da pasta de identidade, carregada por `@font-face` no `tokens.css` (seção 9).
- **Corpo e UI:** Montreal Serial Regular/Medium, se os arquivos existirem na pasta de identidade. Se não existirem, use **Inter** (`@fontsource-variable/inter`) como fonte de corpo.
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
- No mobile vira bottom bar.
 
**PageHeader**
- Esquerda: saudação grande (Montreal Bold) + subtítulo.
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
 
**ListCard** — linhas de 56px, divisor `line`, sem zebra, "Ver tudo" em pílula `muted`.
 
**Botões** (iguais à identidade)
- **Primário:** fundo `accent` (lime), texto `accent-ink`, pílula, seta → opcional.
- **Secundário:** transparente, borda `ink` (claro) / branca (escuro), texto `ink`, pílula.
- **Ação de produto** (enviar, buscar, confirmar dentro de formulário): `primary` com texto branco.
- **Ghost:** texto `ink-2`, hover com fundo `muted`.
- Ícone-botão: círculo de 40px.
 
**Toast** — card com borda `line`, check em quadrado `accent` com ícone `accent-ink`, texto `ink`, X `ink-3` ("Tutor criado com sucesso!").
 
**Chat com o tutor**
- Conversa dentro de um card branco grande.
- Bolha do aluno: fundo `strong`, texto `strong-ink`, avatar à esquerda.
- Resposta da IA: fundo `lavender-soft`, borda `line`, avatar = símbolo aivo.
- **Chip de fonte:** card pequeno com ícone de documento, "Fonte: Aula 3 — Lógica de Programação", borda `line`, clicável.
- Indicador de digitação: três pontos `primary` em pílula `primary-soft`.
- Input em pílula `muted` + botão circular `primary` com ícone de enviar.
 
**Motivo ✦** — padrão de sparkles `chart-3` com opacidade de 30–50%, só em estados vazios, onboarding e no card de destaque.
 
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
  --accent: #B6BD00;
  --accent-hover: #A3A900;
  --accent-ink: #171322;
  --accent-soft: #F4F6D6;
  --accent-soft-ink: #5A5E00;
  --strong: #171322;
  --strong-ink: #FFFFFF;
  --lavender-soft: #F3F0FF;
  --danger: #E5484D;
 
  --chart-1: #2929FF;
  --chart-2: #615CFF;
  --chart-3: #C3B5FF;
  --chart-4: #B6BD00;
  --chart-base: #E4E1F0;
  --chart-grid: #ECEAF4;
 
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
  --accent: #B6BD00;
  --accent-hover: #C6CD1A;
  --accent-ink: #171322;
  --accent-soft: #2A2C12;
  --accent-soft-ink: #D7DC5C;
  --strong: #FFFFFF;
  --strong-ink: #171322;
  --lavender-soft: #2A2440;
  --danger: #FF6369;
 
  --chart-1: #615CFF;
  --chart-2: #8F8BFF;
  --chart-3: #C3B5FF;
  --chart-4: #B6BD00;
  --chart-base: #2C2640;
  --chart-grid: #241F35;
 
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
  --color-accent: var(--accent);
  --color-accent-hover: var(--accent-hover);
  --color-accent-ink: var(--accent-ink);
  --color-accent-soft: var(--accent-soft);
  --color-accent-soft-ink: var(--accent-soft-ink);
  --color-strong: var(--strong);
  --color-strong-ink: var(--strong-ink);
  --color-lavender-soft: var(--lavender-soft);
  --color-danger: var(--danger);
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
 
  --font-display: var(--font-montreal), ui-sans-serif, system-ui, sans-serif;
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
 
```css
/* Fontes, no mesmo tokens.css (dentro de :root) */
--font-montreal: "Montreal Serial";  /* títulos */
--font-body: "Inter Variable";       /* corpo, via @fontsource-variable/inter */

/* Quando os arquivos da Montreal Serial chegarem em docs/identidade-visual/fonts/,
   copie-os para frontend/src/lib/assets/fonts/ e declare: */
@font-face {
  font-family: "Montreal Serial";
  src: url("../assets/fonts/MontrealSerial-Bold.woff2") format("woff2");
  font-weight: 700;
  font-display: swap;
}
/* Se houver Montreal Serial Regular/Medium, use-as em --font-body no lugar de Inter. */
```
 
- Tailwind v4 entra pelo plugin `@tailwindcss/vite` em `frontend/vite.config.ts`.
- Componentes próprios em Svelte, em `frontend/src/componentes/ui/` (base) e `frontend/src/componentes/<feature>/`, usando só as classes dos tokens (`bg-card`, `text-ink`, `rounded-card`…).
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
- [ ] Títulos e números em Montreal Serial Bold, com `tabular-nums` nos números
- [ ] Funciona e tem contraste AA no tema claro **e** no escuro
- [ ] Gradiente de marca e ✦ só onde a seção 7 permite
- [ ] Responsivo: rail vira bottom bar e os cards empilham no mobile
 