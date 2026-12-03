# Identidade visual: aivo

Referência da marca usada na interface. A fonte da verdade visual é o [styleboard](styleboard.png).

![Styleboard da marca aivo](styleboard.png)

## Arquivos

| Arquivo | Para que serve |
|---|---|
| [`styleboard.png`](styleboard.png) | Prancha completa da marca (logo, paleta, tipografia, componentes) |
| [`logo-referencia.webp`](logo-referencia.webp) | Logo original em alta resolução, usado como base do vetor |
| [`aivo-simbolo.svg`](aivo-simbolo.svg) | Símbolo vetorizado a partir do logo de referência (cópia do que está no frontend) |

No frontend:

| Onde | O quê |
|---|---|
| `frontend/src/lib/assets/brand/aivo-simbolo.svg` | Símbolo para usar nas telas (`import simbolo from '#lib/assets/brand/aivo-simbolo.svg'`) |
| `frontend/src/lib/assets/favicon.svg` | Favicon (símbolo sobre fundo Deep Plum) |
| `frontend/static/icons/` | Ícones do PWA (192, 512, maskable e Apple) |
| `frontend/src/lib/styles/tokens.css` | Cores, tipografia e raios como variáveis CSS |

## Paleta

| Nome | Hex | Uso principal |
|---|---|---|
| Electric Blue | `#2929FF` | Início do gradiente da marca |
| Violet | `#615CFF` | Destaques, ícones, links |
| Lavender | `#C3B5FF` | Fim do gradiente, foco, detalhes |
| Lime | `#B6BD00` | Botão primário e palavras de destaque |
| Deep Plum | `#171322` | Superfícies e fundo do ícone |
| White | `#FFFFFF` | Texto principal |

O tema padrão é **escuro**: fundo azul-noite, cartões em Deep Plum e texto branco.

## Tipografia

- Fonte da marca: **Montreal Serial Bold** (títulos e logotipo).
- Ainda não está carregada no projeto. Enquanto isso, `--font-display` cai para as fontes do sistema.
  Para ativá-la, adicione os arquivos da fonte com a licença adequada e declare o `@font-face`.

## Componentes (do styleboard)

- **Botão primário:** fundo Lime, texto Deep Plum, formato pílula, seta `→` opcional.
- **Botão secundário:** fundo transparente, borda branca fina, texto branco, formato pílula.
- **Campo de pergunta:** pílula escura com botão de enviar circular em Violet.
- **Aviso de sucesso:** cartão escuro com ícone de check em Lime.

## Voz

- Slogan curto: **"Aprenda. Evolua."**
- Frase principal: **"Aprender com quem entende."**
- Descrição: **"Seu tutor de IA, com o conteúdo do seu professor."**

## Como os ícones foram gerados

O símbolo foi redesenhado em SVG com formas geométricas (círculos, arcos e curvas) medidas
sobre `logo-referencia.webp`. Os PNGs do PWA foram renderizados a partir desse SVG. Se a marca
ganhar um arquivo vetorial oficial, substitua `aivo-simbolo.svg` e gere os ícones de novo.
