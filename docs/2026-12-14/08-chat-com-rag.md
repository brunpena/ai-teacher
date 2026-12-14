# Chat com RAG, streaming e área de teste do professor

**Mensagem do commit:** `feat(chat): conversa com o tutor com RAG, SSE, limite diário e área de teste`

## O que mudou
- Módulo `chat`: conversas do aluno, histórico com fontes, pergunta com resposta em SSE (`inicio`, `token`, `fontes`, `fim`, `erro`), tentar de novo e avaliação útil/não útil (UC-18, UC-19, UC-20, RF-29 a RF-34).
- Busca vetorial só nos trechos de materiais prontos da própria disciplina, filtrando por escola e disciplina além do RLS; abaixo de `SIMILARIDADE_MINIMA` o trecho não conta (RN-04, RN-05).
- Sem trecho relevante, o tutor responde sem chamar o LLM que não encontrou o assunto e sugere levar a dúvida ao professor; `fontes = []` (RN-05).
- Prompt com regras da plataforma (pt-BR, só o material, recusa fora do tema, Markdown, código e LaTeX), nível de ajuda, instruções do professor e bloqueio de listas e provas (RF-32, RN-06).
- Continuação x assunto novo com uma chamada curta ao LLM (JSON validado; inválido = continuação); continuação busca com a pergunta reescrita, herda o assunto e leva o histórico do assunto atual (RF-42, RF-43, RN-15).
- Limite diário no Redis por escola, aluno e dia de Brasília, com `INCR` + `EXPIREAT`; 429 `LIMITE_DIARIO` com `volta_em`; tentar de novo e área de teste não contam (UC-23, RF-35, RN-07).
- Disciplina arquivada fica somente leitura; sem matrícula ativa, 403; sem material pronto, 409 (RN-02, RN-10, RN-11).
- Fonte de material removido aparece com `removido: true` no histórico (RN-12).
- Área de teste do professor em `/disciplinas/{id}/teste/conversas`, antes da liberação do tutor (UC-15, RF-24).
- Resposta grava modelo, fontes, tokens (do provedor ou estimados, somando as chamadas auxiliares) e latência até o primeiro pedaço, e registra log JSON (RNF-06, RNF-10).
- `core/ai/llm.py`: `chat` e `chat_stream` aceitam `model` e `uso` (opcionais, compatíveis). `AppError` aceita `extra`. Limites novos `MAX_TOKENS_REESCRITA` e `MAX_CARACTERES_TITULO_CONVERSA`. Nginx sem buffer também em `tentar-novamente`.
- Testes em `test_chat.py`; rotas novas no `test_isolamento`.

## Por quê
É a fase 5: o aluno conversa com o tutor da disciplina com respostas baseadas no material do professor e com fonte.

## Arquivos principais
- `backend/app/modules/chat/`
- `backend/app/core/ai/llm.py`
- `backend/app/core/exceptions.py`
- `backend/app/config/limits.py`
- `backend/tests/test_chat.py`
- `infra/nginx/nginx.conf`
- `docs/arquitetura/backend.md`
