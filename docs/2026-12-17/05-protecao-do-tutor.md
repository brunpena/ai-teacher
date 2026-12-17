# Proteção do tutor contra burla e vazamento do prompt

**Mensagem do commit:** `feat(chat): tutor recusa burla e fora do tema e corta vazamento do prompt`

## O que mudou
- `core/ai/protecao.py`: limpa caracteres invisíveis, detecta padrões de injeção de prompt, neutraliza as tags que delimitam cada parte do prompt e detecta, durante o stream, cópia das regras ou das instruções do professor.
- Chat: checagem de escopo com o LLM em paralelo com a busca (UC-18 "fora do tema", RN-04); tentativa de burla e pergunta fora do tema recebem recusa em português.
- Chat: resposta que começa a revelar o prompt é cortada e trocada pela recusa com o evento SSE `substituir` (RN-05, RN-06).
- Chat: uma resposta por conversa de cada vez (trava no Redis): "tentar de novo" em paralelo não gera respostas fora do limite diário.
- Limites novos em `config/limits.py`: `max_tokens_checagem_escopo`, `palavras_seguidas_vazamento`, `trava_resposta_segundos` (RNF-16).
- Front: `useChat` trata o evento `substituir`; o markdown da resposta não carrega imagens (evita mandar a conversa para fora por URL).
- Testes: `test_protecao.py` (funções puras) e casos novos em `test_chat.py`.

## Por quê
O tutor precisa ficar no papel: só o material da disciplina, sem revelar as próprias regras nem as instruções do professor, e sem ser usado para outra coisa.

## Arquivos principais
- `backend/app/core/ai/protecao.py`
- `backend/app/modules/chat/service.py`
- `backend/tests/test_protecao.py`
- `frontend/src/hooks/use-chat.svelte.ts`
