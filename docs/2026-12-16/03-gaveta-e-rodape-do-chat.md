# Gaveta base e rodapé do chat

**Mensagem do commit:** `Unifica as gavetas laterais e o rodapé dos chats`

## O que mudou
- Novo `ui/gaveta.svelte`: gaveta lateral sobre o `<dialog>` com moldura, animação de entrada e saída, fechamento pelo ✕, fundo, Esc/voltar e arrasto para a esquerda.
- `layout/gaveta-navegacao.svelte` passa a usar a `Gaveta` e fica só com o conteúdo, o estado no `storeNavegacaoMobile`, a cascata e o arrasto da borda que abre.
- `chat/gaveta-conversas.svelte` removido: o chat usa a `Gaveta` direto e a lista de conversas do tablet ganha a mesma animação e o arrasto da gaveta de navegação (MOBILE.md, seção 3).
- Novo `chat/rodape-chat.svelte`: anúncio para leitor de tela, aviso de limite ou erro e caixa de mensagem, com o envio que devolve o texto quando a pergunta é recusada. Usado pelo `chat-tutor` (UC-18 a UC-21) e pelo `chat-lateral` (UC-27).
- `motivoBloqueio` no `use-chat`: o mesmo motivo de bloqueio nos dois chats.
- Gaveta na rota `/design`; DESIGN.md (7.1) e MOBILE.md citam a `Gaveta`.

## Por quê
As duas gavetas repetiam a sincronização com o `<dialog>` e a moldura, e só uma tinha animação e arrasto. Os dois chats repetiam o envio, os avisos e a caixa de mensagem.

## Arquivos principais
- `frontend/src/componentes/ui/gaveta.svelte`
- `frontend/src/componentes/layout/gaveta-navegacao.svelte`
- `frontend/src/componentes/chat/rodape-chat.svelte`
- `frontend/src/componentes/chat/chat-tutor.svelte`
- `frontend/src/componentes/chat/chat-lateral.svelte`
- `frontend/src/hooks/use-chat.svelte.ts`
