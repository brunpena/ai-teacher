# Navegação mobile com bolinha e gaveta lateral

**Mensagem do commit:** `feat(front): navegação mobile com bolinha, gaveta lateral e chat em tela cheia`

## O que mudou
- No mobile (abaixo de `md`) o app ocupa a tela inteira: sem moldura, conteúdo numa coluna centralizada de até 680px.
- Barra superior flutuante com a "bolinha" do menu, o título da página e a ação da página (nova conversa no chat).
- Gaveta lateral animada (`<dialog>`) com os itens do papel, as conversas do chat e conta, tema e sair; fecha por toque no fundo, Esc, arrasto ou ao navegar.
- IconRail passa a existir só do `md` para cima (a bottom bar saiu).
- Chat no mobile sem card: mensagens rolam com a página, caixa de mensagem presa embaixo e bolhas ajustadas (UC-18 a UC-21; fonte da resposta mantida, RN-05).
- Modais viram folhas que sobem de baixo no mobile.
- Novo `docs/design/MOBILE.md` e seção 7.1 do DESIGN.md; exemplo na rota `/design`.

## Por quê
Dar ao mobile uma experiência de app de IA atual, com a conversa usando a tela inteira e a navegação sob demanda, em vez de uma barra fixa disputando espaço com o teclado.

## Arquivos principais
- `docs/design/MOBILE.md`
- `docs/design/DESIGN.md`
- `frontend/src/componentes/layout/app-shell.svelte`
- `frontend/src/componentes/layout/barra-superior-mobile.svelte`
- `frontend/src/componentes/layout/botao-menu.svelte`
- `frontend/src/componentes/layout/gaveta-navegacao.svelte`
- `frontend/src/store/store-navegacao-mobile.svelte.ts`
- `frontend/src/componentes/chat/chat-tutor.svelte`
- `frontend/src/componentes/ui/modal.svelte`
