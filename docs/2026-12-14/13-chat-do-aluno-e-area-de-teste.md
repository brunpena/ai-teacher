# Chat com o tutor e área de teste do professor

**Mensagem do commit:** `feat(front): chat com o tutor e área de teste do professor`

## O que mudou
- `hooks/use-chat.svelte.ts`: lista e cria conversas, carrega mensagens, envia a pergunta e lê o SSE (`inicio`, `token`, `fontes`, `fim`, `erro`) com `fetch` + `ReadableStream`. Também cancela, tenta de novo (UC-18), avalia (UC-20, RF-33) e tem o modo `teste` (UC-15).
- Limite diário (RF-35, RN-07): a recusa `LIMITE_DIARIO` vira um aviso com a mensagem do backend, que diz quando o limite volta. As mensagens restantes do dia vêm do evento `inicio`, sem número fixo no front.
- Componentes em `componentes/chat/`: bolha do aluno, resposta do tutor, chips de fonte, avaliação útil/não útil, indicador de digitação, caixa de mensagem, lista de conversas (UC-21), gaveta do mobile, faixa da área de teste e a tela `chat-tutor`.
- Resposta sem fonte aparece com o selo "Sem fonte no material da disciplina", e o front nunca cria fonte (RN-05). Material removido aparece riscado com "material removido" (RN-12).
- `lib/markdown.ts` (RF-32): markdown-it com `html: false`, destaque de código com highlight.js e fórmulas com KaTeX. No navegador o HTML ainda passa pelo DOMPurify. As cores do código usam só tokens.
- Rotas: `(aluno)/minhas-disciplinas/[id]` (UC-18 a UC-21, somente leitura se arquivada pela RN-11 e bloqueada sem tutor liberado pela RN-10) e `(professor)/disciplinas/[id]/testar` (UC-15, RF-24), onde o professor pode abrir o PDF da fonte na página citada.
- `chatApi.urlTentarNovamente`, `erroDaResposta` exportado do `api-client.ts`, tipos dos eventos SSE em `tipos/chat.ts` e ícones novos (enviar, parar, polegares, menu, recarregar).
- Seção "Chat com o tutor" na vitrine da rota `/design`.
- Dependências: `markdown-it`, `@vscode/markdown-it-katex`, `katex`, `highlight.js` e `dompurify`.

## Por quê
O chat é o caso central do produto (UC-18). O RF-30 pede a resposta em tempo real, com fontes (RF-31) e formatação (RF-32). O professor precisa testar o tutor antes de liberar (UC-15, RF-24). A busca só no material da disciplina e as RF-42/RF-43 ficam no backend (RN-04). A tela mostra o que ele devolve.

## Arquivos principais
- `frontend/src/hooks/use-chat.svelte.ts`
- `frontend/src/componentes/chat/`
- `frontend/src/lib/markdown.ts`
- `frontend/src/routes/(aluno)/minhas-disciplinas/[id]/`
- `frontend/src/routes/(professor)/disciplinas/[id]/testar/`
