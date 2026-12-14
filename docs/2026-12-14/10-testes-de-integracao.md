# Testes de integração das fases 3 a 6

**Mensagem do commit:** `test(backend): jornada ponta a ponta, worker no Windows e LLM com raciocínio`

## O que mudou
- `tests/test_jornada.py`: uma jornada só pela API HTTP, com storage real, worker chamado direto e IA falsa. Superadmin cria a escola (UC-06), admin aceita o convite (UC-01), cria a disciplina e atribui o professor (UC-08, UC-09, UC-10), professor configura o tutor com o aviso de não liberado (UC-12, RN-10), testa na área de teste (UC-15), envia dois PDFs pela URL pré-assinada e o worker processa (UC-13, UC-22), aluno entra com código e senha criando a conta (UC-24, RF-44), vê a disciplina (UC-17), conversa por SSE com fonte, continuação e assunto novo sem fonte (UC-18, UC-19, RF-42, RF-43, RN-05), avalia (UC-20), professor vê o painel sem dados do aluno (UC-16, RN-08, RN-15), remove um material (RN-12), superadmin vê o uso (RNF-11), admin arquiva (RN-11). Uma segunda escola confere que nenhuma rota nova vaza dados com ids reais (RN-01).
- A jornada prova que os módulos se entendem: o título da fonte vem de `materiais.titulo`, a página começa em 1, só trecho `pronto` entra, o embedding tem 1024 posições, e o painel lê o que o chat grava (`pergunta_nova`, `assunto`, `fontes=[]`, tokens).
- Worker no Windows: o arq usava o `ProactorEventLoop`, onde o psycopg assíncrono não roda; toda tarefa com banco falhava e o material ficava "pendente" para sempre. O `app/worker.py` deixa um `SelectorEventLoop` pronto no Windows (`tests/test_worker.py`).
- LLM com raciocínio: o `qwen3.5:4b` (padrão local) gastava o `max_tokens` pensando e a resposta voltava vazia ("o serviço de IA falhou"). Nova variável `LLM_REASONING_EFFORT` (enviada como `reasoning_effort` só se preenchida, RNF-14), `none` no `.env.example` e no compose (`tests/test_llm.py`). Resposta vazia agora gera o log `llm_resposta_vazia` (`test_chat.py`).
- Regra 3 do `backend.md`: o chat marca "material removido" com `MaterialService.ids_existentes` em vez de consultar `materiais` no próprio repositório; o SQL da retenção (RN-17) saiu de `chat/tasks.py` para `ChatRepository.apagar_conversas_das_disciplinas`.
- `multi-escola.md`: backend das fases 3 a 6 marcado como feito, com o que falta; lista de testes do `backend.md` atualizada.

## Por quê
Cada módulo foi testado sozinho, com dados semeados à mão. A jornada e o teste real com a API, o worker do arq e o Ollama mostraram dois problemas que os testes isolados não pegavam: o worker não processava nada no Windows e o modelo local não respondia.

## Arquivos principais
- `backend/tests/test_jornada.py`
- `backend/tests/test_worker.py`
- `backend/tests/test_llm.py`
- `backend/app/worker.py`
- `backend/app/core/ai/llm.py`
- `backend/app/config/settings.py`
- `backend/app/modules/chat/service.py`
- `backend/app/modules/chat/repository.py`
- `backend/app/modules/chat/tasks.py`
- `docs/arquitetura/multi-escola.md`
- `docs/arquitetura/backend.md`
- `docs/ia/README.md`
