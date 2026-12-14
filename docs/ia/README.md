# Comunicação com os modelos de IA

Como o backend conversa com os modelos de IA, para que serve cada um e como ligá-los nas funcionalidades do sistema.

## Os dois modelos

O sistema usa **dois modelos com papéis diferentes**. Eles não se substituem.

| Modelo | Exemplo atual | O que recebe | O que devolve | Usado em |
|---|---|---|---|---|
| **LLM** (geração) | `qwen3.5:4b` | Uma conversa (mensagens) | Texto | Responder o aluno |
| **Embeddings** | `bge-m3` | Textos | Vetores de números (1024 posições no `bge-m3`) | Ingestão do material e busca dos trechos relevantes |

- O **LLM** escreve. É ele que produz a resposta que o aluno lê.
- O modelo de **embeddings** não escreve nada. Ele transforma um texto num vetor que representa o seu significado. Textos de assunto parecido geram vetores próximos, e é assim que encontramos no material do professor os trechos que ajudam a responder uma pergunta.

## Como a comunicação funciona

Os dois modelos são chamados pelo **SDK `openai`**, usando o protocolo da API da OpenAI. Esse protocolo virou padrão, então o mesmo código fala com:

- **Ollama** local (desenvolvimento, sem custo)
- OpenAI, OpenRouter, Groq, Together e outros provedores compatíveis

Trocar de provedor ou de modelo é só mudar o `backend/.env`. Nenhum código precisa mudar.

```
                         backend/.env
                              │
                              ▼
                    app/config/settings.py  (Settings)
                              │
                              ▼
                     app/core/ai/clients.py
                 ┌────────────┴────────────┐
                 ▼                         ▼
        get_llm_client()          get_embedding_client()
                 │                         │
                 ▼                         ▼
     app/core/ai/llm.py        app/core/ai/embeddings.py
   chat() / chat_stream()      embed_texts() / embed_query()
                 │                         │
                 ▼                         ▼
          API do LLM               API de embeddings
   (ex.: Ollama /v1/chat/...)   (ex.: Ollama /v1/embeddings)
```

### Arquivos

| Arquivo | Responsabilidade |
|---|---|
| `backend/app/config/settings.py` | Lê as variáveis do `.env` (`get_settings()`) |
| `backend/app/core/ai/clients.py` | Cria **um** cliente para cada API e o reaproveita em todas as chamadas |
| `backend/app/core/ai/llm.py` | Chamadas ao LLM: `chat()` e `chat_stream()` |
| `backend/app/core/ai/embeddings.py` | Geração de vetores: `embed_texts()` e `embed_query()` |

Controllers e services **não devem** criar clientes nem chamar o SDK `openai` diretamente. Sempre passe por `llm.py` e `embeddings.py`, para que configuração, timeout e uma eventual troca de provedor fiquem num lugar só.

## Configuração

Variáveis em `backend/.env` (modelo em `backend/.env.example`):

| Variável | Para quê | Valor local (Ollama) |
|---|---|---|
| `LLM_BASE_URL` | Endereço da API do LLM | `http://localhost:11434/v1` |
| `LLM_API_KEY` | Chave da API do LLM | `ollama` (o Ollama aceita qualquer valor) |
| `LLM_MODEL` | Modelo que gera as respostas | `qwen3.5:4b` |
| `LLM_REASONING_EFFORT` | Raciocínio de modelos que "pensam", enviado como `reasoning_effort`. Vazio: não envia (use vazio em provedor sem suporte) | `none` (sem isso o qwen3.5 gasta o `max_tokens` pensando e a resposta volta vazia) |
| `EMBEDDING_BASE_URL` | Endereço da API de embeddings | vazio (usa `LLM_BASE_URL`) |
| `EMBEDDING_API_KEY` | Chave da API de embeddings | vazio (usa `LLM_API_KEY`) |
| `EMBEDDING_MODEL` | Modelo de embeddings | `bge-m3` |

O timeout das chamadas é de 120 s (`llm_timeout_seconds` em `config/settings.py`), pensando em modelos locais rodando em CPU.

### Rodando localmente com Ollama

```bash
ollama pull qwen3.5:4b
ollama pull bge-m3
ollama serve          # se ainda não estiver rodando
```

Para conferir se os modelos estão disponíveis: `curl http://localhost:11434/v1/models`.

### Usando um provedor na nuvem

Exemplo com LLM na OpenRouter e embeddings continuando no Ollama:

```env
LLM_BASE_URL=https://openrouter.ai/api/v1
LLM_API_KEY=sk-or-...
LLM_MODEL=<modelo do provedor>
EMBEDDING_BASE_URL=http://localhost:11434/v1
EMBEDDING_API_KEY=ollama
EMBEDDING_MODEL=bge-m3
```

## Como usar cada um

### LLM: `chat()` e `chat_stream()`

As duas funções recebem uma lista de mensagens no formato `{"role": ..., "content": ...}`, com `role` sendo `system`, `user` ou `assistant`.

- `system`: instruções do tutor (tom, regras pedagógicas, trechos do material).
- `user`: o que o aluno escreveu.
- `assistant`: respostas anteriores do tutor (histórico da conversa).

**`chat()`** espera a resposta inteira. Use em tarefas internas que não aparecem para o aluno em tempo real: gerar o título de uma conversa, resumir um material, reescrever a pergunta antes da busca.

```python
from app.core.ai.llm import chat

titulo = await chat(
    [
        {"role": "system", "content": "Crie um título de até 6 palavras para a dúvida."},
        {"role": "user", "content": pergunta},
    ],
    temperature=0.2,
)
```

**`chat_stream()`** devolve a resposta aos pedaços, à medida que o modelo gera. Use **sempre que a resposta for para o aluno**, para que o texto apareça na tela enquanto é escrito.

```python
from app.core.ai.llm import chat_stream

async for pedaco in chat_stream(mensagens):
    ...  # envia o pedaço ao front
```

Parâmetros opcionais nas duas:

- `temperature` (padrão `0.3`): quanto menor, mais previsível. Para um tutor que deve se apoiar no material, mantenha baixo.
- `max_tokens`: limite de tamanho da resposta.
- `model`: troca o modelo só nesta chamada (ex.: `tutores.modelo`); `None` usa `LLM_MODEL`.
- `uso`: um `UsoTokens()` que a função preenche com modelo e tokens informados pelo provedor (no streaming, pede `stream_options.include_usage`). Sem ele, a chamada é a mesma de antes.

### Embeddings: `embed_texts()` e `embed_query()`

**`embed_texts(textos)`** gera um vetor para cada texto, na mesma ordem. Envia em lotes de 64 para não sobrecarregar a API. Use na **ingestão**, depois de dividir o material em trechos (chunks).

```python
from app.core.ai.embeddings import embed_texts

vetores = await embed_texts([chunk.texto for chunk in chunks])
# salvar cada vetor junto do seu chunk na coluna pgvector
```

**`embed_query(pergunta)`** gera o vetor de uma única pergunta. Use na **busca**, para comparar a pergunta com os chunks salvos.

```python
from app.core.ai.embeddings import embed_query

vetor = await embed_query(pergunta)
# buscar no Postgres os chunks mais próximos desse vetor
```

## Como ligar no sistema

### 1. Ingestão do material (embeddings)

```
PDF do professor ──▶ extrair texto ──▶ dividir em chunks ──▶ embed_texts() ──▶ Postgres (pgvector)
                     (PyMuPDF)          (materials)                              texto + vetor
```

Fica no módulo `app/modules/materials/` (no `service.py`). Roda quando o professor envia um material, não quando o aluno pergunta.

### 2. Resposta ao aluno (embeddings + LLM)

```
pergunta do aluno
      │
      ▼
embed_query() ──▶ busca vetorial no Postgres ──▶ chunks mais relevantes   (chat)
                                                        │
                                                        ▼
                         monta as mensagens: system (regras + chunks) + histórico + pergunta
                                                        │
                                                        ▼
                                  chat_stream() ──▶ SSE ──▶ SvelteKit ──▶ tela do aluno
                                                                          (chat)
```

Exemplo de rota com streaming via SSE:

```python
import json

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.core.ai.llm import chat_stream

router = APIRouter()


@router.post("/chat")
async def responder(payload: PerguntaIn):
    mensagens = montar_mensagens(payload)  # system + chunks + histórico + pergunta

    async def eventos():
        async for pedaco in chat_stream(mensagens):
            yield f"data: {json.dumps({'texto': pedaco})}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(eventos(), media_type="text/event-stream")
```

O pedaço vai dentro de um JSON porque o texto pode conter quebras de linha, que quebrariam o formato do SSE.

## Regras importantes

1. **Ingestão e busca precisam usar o mesmo modelo de embeddings.** Vetores de modelos diferentes não são comparáveis. Se `EMBEDDING_MODEL` mudar, **todo o material precisa ser reprocessado**.
2. **O tamanho do vetor precisa bater com a coluna do banco.** O `bge-m3` gera 1024 números, então a coluna pgvector deve ser `vector(1024)`. Outro modelo pode ter outro tamanho (o `text-embedding-3-small`, por exemplo, gera 1536) e exige uma migration.
3. **O LLM pode ser trocado à vontade.** Mudar `LLM_MODEL` ou o provedor não afeta os dados salvos, só a qualidade e o custo das respostas.
4. **As funções são assíncronas.** Chame com `await` dentro de rotas `async def`, para não travar o servidor enquanto o modelo responde.
5. **Chaves de API ficam só no `.env` do backend.** O front nunca fala direto com os modelos.

## Problemas comuns

| Sintoma | Causa provável |
|---|---|
| `APIConnectionError` | Ollama parado ou `LLM_BASE_URL` errada |
| `NotFoundError` citando o modelo | Modelo não baixado (`ollama pull <modelo>`) ou nome diferente em `LLM_MODEL` / `EMBEDDING_MODEL` |
| `APITimeoutError` | Modelo lento demais na máquina. Use um modelo menor ou aumente `llm_timeout_seconds` |
| `AuthenticationError` | `LLM_API_KEY` ou `EMBEDDING_API_KEY` inválida no provedor na nuvem |
| Busca trazendo trechos sem relação | Material salvo com um modelo de embeddings e busca feita com outro (ver regra 1) |
