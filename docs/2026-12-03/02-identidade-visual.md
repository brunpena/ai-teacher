# Identidade visual da aivo

**Mensagem do commit:** `Adiciona a identidade visual da aivo`

## O que mudou
- Styleboard e logo de referência movidos para `docs/identidade-visual/`, com um README explicando paleta, tipografia, componentes e voz.
- Símbolo da marca redesenhado em SVG vetorial a partir do logo de referência.
- Favicon trocado pelo símbolo da aivo sobre fundo Deep Plum.
- Design tokens (cores, fontes, raios) em `tokens.css`, carregados no layout raiz com tema escuro.
- README ganhou a seção "Identidade visual".

## Por quê
A marca chegou como imagens soltas em `static/`, onde seriam publicadas no site sem uso. Agora as referências ficam na documentação, e o que a interface usa virou vetor e variáveis CSS.

## Arquivos principais
- `docs/identidade-visual/README.md`
- `frontend/src/lib/assets/brand/aivo-simbolo.svg`
- `frontend/src/lib/assets/favicon.svg`
- `frontend/src/lib/styles/tokens.css`
- `frontend/src/routes/+layout.svelte`
