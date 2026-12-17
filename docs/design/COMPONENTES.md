# COMPONENTES.md: como criar componentes e ícones do aivo

> Complementa o [DESIGN.md](DESIGN.md) (tokens, cores e visual de cada componente) e o [MOBILE.md](MOBILE.md) (navegação e telas no celular). Este documento diz **como construir**: organização, peso, ícones e comportamento no mobile. Vale para todo componente novo ou alterado em `frontend/src/componentes/`.

---

## 1. Princípios

- **Leve:** nada de biblioteca de UI nem de ícones. Componentes são Svelte puro com classes Tailwind dos tokens. O que é pesado carrega só quando for usado (seção 2).
- **Minimalista:** um card, um título, uma ação principal. Sem bordas duplas, sem sombra extra, sem ícone decorativo que não diga nada. Se tirar o elemento e a tela continuar clara, ele não entra.
- **Moderno:** pílulas, raios grandes, hairlines `line`, Jost nos títulos e números, transições curtas (150–200ms, `ease-out`).
- **Harmônico:** mesmo conceito, mesmo ícone, mesmo tom, mesma posição em todas as telas. Antes de criar, procure o componente parecido em `ui/` ou na pasta da feature e reuse.

---

## 2. Peso e carregamento

| Regra | Como |
|---|---|
| Ícones sem requisição | SVG inline com um `<path>` (seção 4). Nunca `<img>` de ícone nem fonte de ícones. |
| Fontes self-hosted | Jost e Inter vêm do `@fontsource-variable`; nada carrega do Google. |
| Dependência pesada é sob demanda | `import()` dinâmico dentro do componente que precisa. Exemplos: `pdfjs-dist` no `leitor-pdf.svelte` e o markdown (markdown-it, KaTeX e highlight.js, ~160 KB gzip) no `conteudo-markdown.svelte`. |
| Pré-carregar quando ajudar | Se a tela vai precisar logo, peça com o navegador ocioso (`requestIdleCallback`, com `setTimeout` de reserva para o Safari do iOS). O chat faz isso com o markdown. |
| Enquanto carrega | Mostre algo útil no mesmo espaço (texto puro, skeleton do `Carregando`), sem pular o layout. |
| Animação barata | Só `transform` e `opacity`. Nada de animar `width`, `height` ou `top`. Respeite `prefers-reduced-motion` (a regra global do `tokens.css` já zera). |
| Imagens | SVG para marca e ilustração; foto só com `width`/`height` e `loading="lazy"`. |

Para medir: `npx vite build` no `frontend/` lista o peso de cada chunk. Um chunk novo acima de 50 KB gzip na rota inicial precisa de justificativa no registro do commit.

---

## 3. Organização

```
frontend/src/componentes/
├── ui/            base reutilizável, sem regra de negócio (botao, card, abas, icone…)
├── layout/        casca do app: app-shell, icon-rail, barra e gaveta do mobile
├── <feature>/     chat/, materiais/, dashboard/, aluno/, escola/…
└── design/        vitrine da rota /design
```

- **Nomes** em português, arquivo em kebab-case (`card-disciplina.svelte`), import com o alias (`#componentes/ui/index.ts`, `#lib/...`).
- **`ui/`** exporta tudo pelo `index.ts`. Componente de feature é importado pelo caminho do arquivo.
- **Props** em português e no padrão do projeto:
  - `class` sempre aceito e juntado com `cn()` (a classe de quem chama vence);
  - `rotulo` é o nome acessível de quem não tem texto visível;
  - `icone` recebe um `NomeIcone`;
  - eventos como `on<verbo>` (`onfechar`, `onselecionar`).
- **Comentário no topo** do `<script>`: o que é, onde aparece e as regras do DESIGN.md/UC que segue.
- **Um componente, uma responsabilidade.** Se o arquivo passa de ~200 linhas ou repete um bloco em duas telas, extraia.
- **Toda peça nova ou alterada aparece na rota `/design`**, nos dois temas.

Modelo mínimo:

```svelte
<script lang="ts">
	import { cn } from '#lib/classes.ts';
	import { Icone } from '#componentes/ui/index.ts';
	import type { NomeIcone } from '#componentes/ui/icones.ts';

	/** Selo de status de um material (UC-xx). Fundo `primary-soft`, um acento só. */
	let {
		texto,
		icone = null,
		class: classe = ''
	}: { texto: string; icone?: NomeIcone | null; class?: string } = $props();
</script>

<span class={cn('inline-flex h-7 items-center gap-1.5 rounded-full bg-primary-soft px-3 text-xs font-medium text-primary-soft-ink', classe)}>
	{#if icone}<Icone nome={icone} tamanho={14} />{/if}
	{texto}
</span>
```

---

## 4. Ícones

Os ícones do aivo são desenhados para este projeto e ficam num arquivo só: `frontend/src/componentes/ui/icones.ts`. O componente `Icone` (`ui/icone.svelte`) desenha qualquer um deles. Não há pacote externo: importar um ícone é importar do próprio sistema.

### 4.1 Uso

```svelte
<script lang="ts">
	import { Icone, BotaoIcone } from '#componentes/ui/index.ts';
</script>

<Icone nome="disciplina" />                       <!-- 20px, cor do texto do pai -->
<Icone nome="fonte" tamanho={14} class="text-ink-2" />
<BotaoIcone icone="remover" rotulo="Remover a Aula 3" />
<Icone nome="alerta" rotulo="Erro" />              <!-- sozinho e com sentido: ganha nome -->
```

- **Cor:** sempre pelo `currentColor`. Quem usa põe o token na classe (`text-ink-2`, `text-primary-soft-ink`). Nunca cor dentro do SVG.
- **Tamanhos:** 14 (chip, badge, erro de campo), 16 (aba, avaliação), 18 (botão, linha de lista), 20 (navegação, KPI, padrão), 24 (cabeçalho de acesso). Fora disso, só a marca.
- **Acessibilidade:** o ícone é decorativo (`aria-hidden`). O nome fica no botão ou link (`rotulo` do `BotaoIcone`, texto do link). Use `rotulo` no `Icone` só quando ele estiver sozinho e carregar sentido.
- **Ver todos:** rota `/design`, seção "Ícones", agrupados e com o nome selecionável para copiar.

### 4.2 Desenho

| Regra | Valor |
|---|---|
| Grade | `viewBox="0 0 24 24"` |
| Área viva | de 2 a 22 (2px de respiro em cada lado) |
| Traço | 1.75px, `stroke-linecap` e `stroke-linejoin` redondos |
| Preenchimento | nenhum. Exceção: `marca` (o ✦), listado em `PREENCHIDOS` |
| Elementos | um `<path>` só. Vários traços vão no mesmo `d`, separados por `M` |
| Cantos | raio de 1 a 2 nas formas (cards, páginas); pontas retas só em setas e cruzes |
| Detalhe | no máximo 2 ou 3 linhas internas. A 16px o ícone ainda tem que ser lido |
| Estilo | geométrico e aberto, parente do símbolo aivo. Nada de perspectiva, sombra ou gradiente |

### 4.3 Nomes: um conceito, um ícone

- O nome é o **conceito**, não o desenho: `disciplina` (e não `caderno`), `prova` (e não `prancheta`), `fonte` (e não `marcador`).
- **Dois conceitos nunca dividem um ícone**, e um conceito nunca usa dois. Disciplina é sempre o caderno, no rail, na gaveta, no card e no KPI.
- **Ações** usam o verbo: `copiar`, `baixar`, `remover`, `enviar-arquivo`. Não gire um ícone para fazer outro (`seta-direita` com `rotate-180` virou `seta-esquerda`).
- Português, kebab-case, sem acento.

Mapa atual:

| Grupo | Ícone | Onde |
|---|---|---|
| Conceitos | `disciplina` | navegação do aluno, professor e admin, card de disciplina, KPI |
| | `tutor` | aba Tutor (aluno e professor), aviso do teste |
| | `testar` | aba Testar tutor |
| | `material` | aba Material do tutor, item do acervo, arquivo aberto |
| | `lista` | aba Listas |
| | `acompanhamento` | aba Acompanhamento / Materiais |
| | `prova` | aba Provas antigas |
| | `fonte` | chip de fonte da resposta (RN-05) |
| | `sem-fonte` | KPI e lista de respostas sem fonte |
| | `conversa` | perguntas, conversas, respostas avaliadas |
| | `painel` | Painel da escola, aba Painel, médias |
| | `uso` | Uso e custo de IA (superadmin) |
| | `acesso` | aba Acesso e alunos |
| | `escola`, `usuarios`, `usuario`, `convite`, `destinos` | escolas, membros, conta, convites, onde o material aparece |
| Ações | `mais`, `menos`, `fechar`, `check`, `enviar`, `parar`, `enviar-arquivo`, `baixar`, `copiar`, `remover`, `recarregar`, `sair`, `polegar-cima`, `polegar-baixo` | botões |
| Interface | `menu`, `seta-direita`, `seta-esquerda`, `seta-cima-direita`, `chevron-baixo`, `olho`, `olho-fechado`, `sol`, `lua`, `info`, `alerta` | navegação, campos, tema, avisos |
| Marca | `marca` | o ✦: estados vazios, acesso, "pensando". Fundo decorativo pelo `MotivoMarca` |

O ✦ nunca vai como caractere de texto: cada sistema desenha o glifo de um jeito (no Android pode virar emoji). Use `<Icone nome="marca" />` ou `<MotivoMarca />`.

### 4.4 Criar um ícone novo

1. Confira o mapa acima e a vitrine `/design`: se o conceito já tem ícone, use-o.
2. Desenhe na grade de 24 seguindo a 4.2 (Figma ou à mão, com o traço de 1.75). Exporte só o `d` do path, sem `fill`, `stroke` nem `transform`.
3. Acrescente em `icones.ts` no grupo certo (`DOMINIO`, `ACOES`, `INTERFACE`, `MARCA`), com um comentário de uma linha dizendo o conceito e o desenho.
4. Use em pelo menos um lugar no mesmo commit (ícone sem uso não entra) e atualize o mapa da 4.3.
5. Abra `/design` nos dois temas e confira em 16 e 20px ao lado dos vizinhos: mesma espessura e mesmo "peso" visual.

---

## 5. Mobile e orientação

O detalhe da navegação está no [MOBILE.md](MOBILE.md). Na hora de construir um componente:

- **Retrato primeiro.** Desenhe para 360–430px de largura, numa coluna de até 680px.
- **Alvo de toque de 44px** abaixo do `md` (`h-11`/`size-11`), 36–40px do `md` para cima.
- **Cards empilham** (`grid` de 1 coluna, 2 para KPIs a partir de 360px), padding de 16px no mobile, gap de 12px.
- **Faixas horizontais** (abas, chips de fonte) rolam de borda a borda (`-mx-4 px-4`), sem barra de rolagem, com o esmaecido nas bordas que o `Abas` já aplica. O item ativo é trazido para a tela.
- **Paisagem:** um celular deitado passa de 768px e cai no layout de desktop, com pouca altura. Abaixo de 560px de altura a moldura e o IconRail ficam compactos e o rail rola (`[@media(max-height:560px)]`). Componente com altura fixa precisa caber em 360px de altura ou rolar por dentro.
- **Teclado:** campos com texto de 16px (evita o zoom do iOS) e `enterkeyhint` quando houver ação.
- **Safe areas:** quem fica preso no topo ou embaixo soma `env(safe-area-inset-*)`.
- **Modal** vira folha de baixo sozinho (`ui/modal.svelte`); não crie um modal próprio.

---

## 6. Checklist do componente

- [ ] Reusa o que já existe em `ui/` ou na feature; nada duplicado
- [ ] Só tokens do DESIGN.md, um acento forte por card
- [ ] Ícones do `icones.ts`, um por conceito, sem glifo de texto (✦, ✕, →)
- [ ] Nenhuma dependência nova pesada na rota inicial; o que é pesado vem por `import()`
- [ ] 44px de toque no mobile, foco visível, nome acessível em todo botão de ícone
- [ ] Funciona em retrato (360px) e deitado (844×390), nos temas claro e escuro
- [ ] Aparece na rota `/design`
