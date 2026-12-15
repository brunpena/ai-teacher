# Avatar do tutor em forma de livro

**Mensagem do commit:** `feat(front): avatar do tutor em forma de livro, com estados animados`

## O que mudou
- Novo `AvatarLivro` (SVG próprio): livro fechado quando `inativo`, aberto com halo, faíscas e anel girando quando `processando`, aberto e parado quando `respondendo`.
- A abertura e o fechamento animam (capa girando na lombada, livro crescendo da base); sem animação com `prefers-reduced-motion`.
- A resposta do tutor e o indicador de digitação usam o livro no lugar do símbolo aivo; tipo `EstadoAvatar`.
- Esquema de referência em `docs/design/image.png`.

## Por quê
Dar ao tutor uma cara própria e mostrar ao aluno, sem texto a mais, se ele está buscando no material ou já escrevendo a resposta.

## Arquivos principais
- `frontend/src/componentes/chat/avatar-livro.svelte`
- `frontend/src/componentes/chat/resposta-tutor.svelte`
- `frontend/src/componentes/chat/indicador-digitacao.svelte`
- `frontend/src/tipos/chat.ts`
- `docs/design/image.png`
