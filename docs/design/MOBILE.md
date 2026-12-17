# MOBILE.md — experiência mobile do aivo

> **Status:** aprovado e implementado (2026-12-15). Complementa o [DESIGN.md](DESIGN.md) (seção 7.1): no mobile o IconRail vira bolinha + gaveta e a moldura `surface` e o card branco do chat somem. Itens marcados com *(próximo passo)* ainda não foram feitos; a lista está na seção 8.
>
> Vale para telas abaixo do breakpoint `md` (< 768px). Do `md` para cima continua o layout atual (IconRail + moldura).

---

## 1. Conceito

**Uma conversa, a tela inteira.** No celular o aivo se comporta como um app de IA atual: nada de moldura, nada de barra de navegação fixa disputando espaço com o teclado. O conteúdo fica numa coluna centralizada, a navegação some num botão redondo no canto superior esquerdo e reaparece como uma gaveta lateral quando o usuário pede.

Princípios:

- **Tela cheia:** o conteúdo vai de borda a borda (respeitando as safe areas do iOS/Android). Fundo `canvas` direto, sem `surface` arredondada em volta.
- **Centralizado:** saudação, estado vazio, mensagens e input alinhados numa coluna única, com respiro igual dos dois lados.
- **Navegação sob demanda:** um único ponto de entrada (a bolinha), uma única gaveta com tudo.
- **O polegar manda:** ações frequentes (digitar, enviar, sugestões) ficam na metade de baixo; navegação, que é rara, fica em cima.

---

## 2. Anatomia da tela

```
┌─────────────────────────────────┐  ← safe-area-inset-top
│ (●)      Lógica de Prog.     (+)│  barra superior flutuante, 56px
│                                 │
│                                 │
│                ✦                │
│        Olá, Bruno!              │  estado vazio centralizado
│   Pergunte sobre o material     │  (some quando há mensagens)
│      da disciplina.             │
│                                 │
│                                 │
│  ┌──────────────┐ ┌───────────┐ │  sugestões em chips
│  │ Resumir aula 3│ │ Exercícios│ │  (próximo passo)
│  └──────────────┘ └───────────┘ │
│ ┌─────────────────────────────┐ │
│ │ Pergunte ao tutor…       (➤)│ │  input em pílula, fixo embaixo
│ └─────────────────────────────┘ │
└─────────────────────────────────┘  ← safe-area-inset-bottom
```

### 2.1 Barra superior flutuante

- Altura 56px, fixa no topo, sem borda e sem fundo sólido: fundo `canvas` com 80% de opacidade e `backdrop-blur` (o conteúdo passa por baixo, desfocado, ao rolar). Ao rolar, ganha um divisor `line` de 1px embaixo.
- **Esquerda — a bolinha (botão de menu):** círculo de 44px, fundo `card`, borda `line`, `shadow-card`, ícone de menu (três linhas, a de baixo mais curta) em `ink`. É o único ponto de entrada da navegação. *(Próximo passo: ponto `danger` de notificação, quando houver notificações.)*
- **Centro — título:** o título do `PageHeader` em Jost 15px semibold, `ink`. Nas telas comuns ele aparece (fade de 200ms) só depois de rolar o cabeçalho da página, para não repetir o título. No chat (`PageHeader compacto`) fica sempre visível e o cabeçalho da página some. *(Próximo passo: tocar no nome da disciplina abre uma folha para trocar de disciplina.)*
- **Direita — ação da tela:** círculo de 44px no mesmo estilo da bolinha, emprestado pela página. No chat: "nova conversa" (ícone +). Sem ação, fica um espaço vazio do mesmo tamanho e o título continua centralizado.

### 2.2 Coluna de conteúdo

- Largura: `min(100%, 680px)`, centralizada, padding lateral de 16px (20px a partir de 400px de largura).
- Começa abaixo da barra superior (56px + safe area) e termina acima do input.
- Rolagem só nessa coluna; a barra superior e o input ficam parados.

---

## 3. A gaveta lateral (sidebar)

Tocar na bolinha abre a gaveta, que reúne o que hoje está no IconRail **e** na lista de conversas num lugar só.

```
┌──────────────────────────┬──────┐
│ [A✦] aivo            (✕) │░░░░░░│
│                          │░░░░░░│
│ ▣ Minhas disciplinas     │░░░░░░│  itens do papel
│                          │░░░░░░│  (ativo: fundo strong)
│ ──────────────────────── │░░░░░░│
│ ┌──────────────────────┐ │░░░░░░│  seção emprestada pela
│ │ +  Nova conversa     │ │░░░░░░│  página (só no chat)
│ └──────────────────────┘ │░░░░░░│
│ CONVERSAS ANTERIORES     │░░░░░░│  label 12px
│ Recursão em Python       │░░░░░░│
│ Lista de exercícios 2    │░░░░░░│
│ Dúvida sobre ponteiros   │░░░░░░│
│ …                        │░░░░░░│  (rola só esta lista)
│ ──────────────────────── │░░░░░░│
│ (B) Minha conta  ◐   ⇥   │░░░░░░│  conta, tema, sair
└──────────────────────────┴──────┘
   gaveta: 85% da largura,        fundo escurecido,
   máx. 320px                     toque fecha
```

### 3.1 Estrutura

- Largura `min(85vw, 320px)`, altura total da tela, fundo `card-raised`, borda direita `line`, raio `22px` só nos cantos da direita.
- **Topo:** símbolo aivo em tile de 36px `primary-soft` (o mesmo do IconRail) + "aivo" em Jost Bold; botão fechar (✕) circular à direita.
- **Navegação:** os mesmos itens de `lib/navegacao.ts`, agora com ícone + rótulo, linhas de 48px. Ativo: fundo `strong`, texto `strong-ink`, raio 14px. Inativo: `ink-2`, toque com fundo `muted`.
- **Seção da página:** a página pode emprestar um bloco para a gaveta (`storeNavegacaoMobile.registrar`). No chat é a `ListaConversas`: botão "Nova conversa" e as conversas anteriores; a aberta ganha fundo `primary-soft` e texto `primary-soft-ink`. Só esta seção rola. *(Próximo passo: pressionar e segurar para renomear ou apagar.)*
- **Rodapé fixo:** divisor `line`, avatar redondo + "Minha conta" (o token de sessão não traz o nome), alternar tema e sair.

### 3.2 Animação

| Momento | Gaveta | Fundo (backdrop) | Conteúdo da página |
|---|---|---|---|
| Abrir | `translateX(-100%)` → `0`, 280ms, `cubic-bezier(0.32, 0.72, 0, 1)` | `ink` com opacidade 0 → 40% + blur de 2px, 200ms | parado (só escurece) |
| Fechar | posição atual → `-100%`, 220ms, `ease-in` | 40% → 0, 180ms | parado |
| Itens | entram em cascata: opacidade 0 → 1 e `translateX(-8px)` → 0, 30ms de atraso entre eles, só na primeira abertura da sessão | — | — |

- O conteúdo da página não desliza junto: um `transform` no conteúdo quebraria os elementos `fixed` dele (como a caixa do chat). A bolinha também não gira, porque a gaveta a cobre.
- **Gestos:** arrastar da borda esquerda (primeiros 20px) por mais de 40px abre a gaveta; arrastar a gaveta para a esquerda a acompanha com o dedo e, ao soltar, fecha se passou de 40% da largura (ou com velocidade alta); senão volta. No Safari do iOS o gesto de borda é do navegador (voltar) e tem prioridade.
- **Fechar:** toque no fundo, botão ✕, tecla Esc, gesto de voltar do Android, ou escolher qualquer item (navega e fecha).
- Com `prefers-reduced-motion`: a regra global do `tokens.css` zera as animações (abre e fecha sem movimento).

### 3.3 Acessibilidade

- Usa a `Gaveta` (`componentes/ui/gaveta.svelte`), sobre o `<dialog>` nativo: foco preso, Esc fecha, página inerte por trás. A mesma base serve a gaveta de conversas do chat no tablet.
- A bolinha tem `aria-label="Abrir menu"`, `aria-expanded` e `aria-controls` apontando para a gaveta. Ao fechar, o foco volta para ela.
- Toda área tocável tem no mínimo 44×44px.

---

## 4. Chat com o tutor (tela principal do aluno)

### 4.1 Estado vazio (conversa nova)

- Tudo centralizado na vertical e na horizontal, no espaço entre a barra e o input.
- Avatar do tutor (o livro da seção 7.2 do DESIGN.md) em 64px, com o motivo de sparkles `chart-3` a 30–40% em volta (único lugar com o motivo nesta tela).
- "Pergunte ao {tutor}" em Jost Bold 28px, tracking -0.02em, `ink`. Abaixo, 15px `ink-2`, o lembrete de que as respostas usam só o material da disciplina e mostram a fonte.
- *(Próximo passo: saudação com o nome do aluno, que hoje não vem na sessão, e 3–4 chips de sugestão acima do input.)*

### 4.2 Conversa

- **Sem card branco em volta** (no desktop ele continua): as mensagens ficam direto sobre o `canvas`, na coluna centralizada. Isso dá a sensação de tela cheia.
- **Mensagem do aluno:** alinhada à direita, bolha `strong` com texto `strong-ink`, largura máxima de 85%, raio 22px com o canto inferior direito em 6px. Sem avatar no mobile (economiza espaço).
- **Resposta do tutor:** largura total da coluna, sem bolha: o texto em markdown em `ink`, 15px, com o avatar do tutor (o livro, 32px) acima. O nome do tutor fica só para leitores de tela.
- **Chip de fonte** (RN-05) logo abaixo de cada resposta, como hoje: card pequeno, borda `line`, ícone de documento, "Fonte: Aula 3", em rolagem horizontal quando forem vários.
- **Avaliação da resposta** (útil / não útil): ícones de 32px `ink-2` em linha embaixo da resposta; no toque a área clicável chega a 44px.
- **Digitando:** três pontos `primary` em pílula `primary-soft`, alinhados à esquerda.
- Espaço entre mensagens: 24px. A lista não tem rolagem própria: rola a página. Enquanto a resposta chega, a página acompanha o fim, a não ser que o usuário tenha subido para ler; ao enviar uma pergunta, volta a acompanhar. *(Próximo passo: botão circular "↓" acima do input quando o usuário estiver longe do fim.)*

### 4.3 Input

- Fixo embaixo, centralizado na mesma coluna, a 12px da borda inferior + safe area.
- Fica num rodapé fixo com fundo `canvas` 90% + blur, junto com os avisos (limite diário, erro). A altura do rodapé vira folga embaixo da lista, para a última mensagem não ficar escondida.
- Pílula fundo `card`, borda `line`, `shadow-card`. Cresce com o texto até 192px e depois rola por dentro.
- Placeholder "Pergunte ao tutor…" em `ink-3`, texto 16px (evita o zoom automático do iOS). Tecla Enter do teclado virtual marcada como "enviar" (`enterkeyhint`).
- Botão enviar circular de 40px, `primary`, ícone `primary-ink`; fica com 50% de opacidade quando vazio. Durante a resposta vira botão "parar" (`strong`, quadrado dentro do círculo).
- Abaixo do input, em 11px `ink-3` centralizado: "O tutor responde só com o material da disciplina." (reforça RN-04).
- Quando o teclado abre, o input sobe junto (`interactive-widget=resizes-content` no viewport do `app.html`).

---

## 5. Demais telas (professor, admin, superadmin)

Mesma barra superior e mesma gaveta. O conteúdo segue a coluna centralizada:

- **PageHeader no mobile:** continua no conteúdo, com o título em Jost Bold 26px; ao rolar, o título passa para a barra. *(Próximo passo: busca como ícone de lupa na barra, expandindo para um campo.)*
- **Cards:** largura total da coluna, empilhados, gap de 12px, padding de 16px. StatCards em grade de 2 colunas quando couberem (números em `tabular-nums`), senão 1.
- **Modais** viram folhas de baixo: sobem em 280ms (mesma curva da gaveta), largura total, raio 22px só em cima, alça de 36×4px `line`, altura máxima 90% da tela e folga da safe area embaixo.
- *(Próximo passo: gráficos com rolagem horizontal, ações de linha num menu "…" e o CTA principal da tela fixo embaixo, no mesmo lugar do input do chat.)*

---

### 5.1 Celular deitado (paisagem)

Deitado, o celular passa de 768px de largura e mostra o layout de desktop (IconRail + moldura), mas com uns 360–430px de altura. Abaixo de 560px de altura a moldura encolhe a margem para 8px, o IconRail fica compacto e rola por dentro, sem cortar itens. As faixas de abas continuam rolando na horizontal. Regras para componentes em [COMPONENTES.md](COMPONENTES.md), seção 5.

## 6. Medidas e tokens

| Elemento | Medida | Tokens |
|---|---|---|
| Barra superior | 56px + safe area | `canvas` 80% + blur, divisor `line` ao rolar |
| Bolinha / botões da barra | 44px, círculo | `card`, `line`, `shadow-card`, ícone `ink` |
| Gaveta | `min(85vw, 320px)` | `card-raised`, `line`, raio 22px |
| Item de navegação | 48px de altura, raio 14px | ativo `strong`/`strong-ink` |
| Coluna de conteúdo | `min(100%, 680px)`, padding 16–20px | `canvas` |
| Bolha do aluno | máx. 85%, raio 22px (6px no canto) | `strong`/`strong-ink` |
| Input | mín. 52px, pílula | `card`, `line`, enviar `primary` |
| Chips de sugestão | 36px, pílula | `card`, `line`, `ink` |
| Backdrop | — | `ink` a 40% |

Nenhuma cor nova: tudo usa os tokens do DESIGN.md e funciona nos dois temas (no escuro a barra fica `canvas` escuro com blur e a gaveta usa o `card-raised` do tema escuro). A cor da barra do navegador (`theme-color`) acompanha o tema escolhido no app: o `store-tema` copia o valor de `--canvas`.

---

## 7. Onde está no código

- `componentes/layout/app-shell.svelte`: abaixo de `md`, sem moldura e com a coluna centralizada; monta a barra e a gaveta.
- `componentes/layout/barra-superior-mobile.svelte`, `botao-menu.svelte` (a bolinha) e `gaveta-navegacao.svelte` (conteúdo da gaveta, sobre a `ui/gaveta.svelte`, que tem a moldura, as animações e o arrasto para fechar).
- `store/store-navegacao-mobile.svelte.ts`: gaveta aberta, título da barra e o que a página empresta (`registrar({ secao, acao })`).
- `componentes/layout/icon-rail.svelte`: só do `md` para cima. `componentes/layout/page-header.svelte`: passa o título para a barra; prop `compacto` para o chat.
- `componentes/chat/*`: chat em tela cheia, caixa presa embaixo, bolhas do mobile. A lista de conversas na `Gaveta` continua só entre `md` e `lg`.
- `componentes/ui/modal.svelte`: folha de baixo no mobile.
- Animações (`gaveta-*`, `fundo-*`, `item-entrar`, `folha-subir`) em `lib/styles/tokens.css`.
- Rota `/design`: barra de exemplo e a gaveta aberta pela bolinha.

## 8. Próximos passos

- Trocar de disciplina pelo título da barra (folha de baixo).
- Chips de sugestão e saudação com o nome do aluno no estado vazio do chat.
- Botão "↓" para voltar ao fim da conversa.
- Pressionar e segurar uma conversa para renomear ou apagar.
- Busca na barra, ponto de notificação na bolinha, CTA fixo embaixo nas telas de gestão e arrastar a folha para fechar.
