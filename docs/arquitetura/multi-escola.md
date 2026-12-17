# Arquitetura multi-escola

O ai-teacher atende várias escolas num único sistema: um banco, um backend e um front compartilhados, com os dados de cada escola separados por `escola_id` e protegidos por Row Level Security no Postgres.

A arquitetura aqui é a versão completa, com as peças que um sistema desse porte usa em produção: load balancer, várias instâncias da API, Redis, worker, storage de arquivos e observabilidade. A UTFPR sozinha não exige tudo isso. O objetivo é aprender montando cada peça, primeiro localmente com Docker e depois em produção.

> A organização das pastas segue [backend.md](backend.md) e [frontend.md](frontend.md). Este documento descreve **o que** o sistema faz; aqueles dois dizem **onde** cada código fica.

## Stack

| Camada | Tecnologia |
| --- | --- |
| Front-end e BFF | SvelteKit + TypeScript, PWA |
| API | Python, FastAPI, Uvicorn, Pydantic |
| Banco | PostgreSQL 16 + pgvector (Supabase em produção) |
| ORM e migrations | SQLAlchemy 2 (async, driver psycopg 3) + Alembic |
| Fila, cache e rate limit | Redis + arq + slowapi |
| Arquivos | Storage compatível com S3 (RustFS local, Cloudflare R2 em produção) |
| IA | API compatível com OpenAI (LLM e embeddings) via SDK `openai` |
| Auth | Própria: Argon2, PyJWT, cookies httpOnly |
| E-mail | SMTP, enviado pelo worker com `smtplib` (Mailpit no dev) |
| Observabilidade | Sentry (erros), Langfuse (chamadas ao LLM), logs JSON |
| Deploy | Vercel (front), Render (API, worker, Redis) |

Decisões em relação à primeira versão do projeto: SQLAlchemy puro no lugar de SQLModel (o RLS e as queries vetoriais ficam mais simples), e arq como fila de tarefas por ser assíncrono como o FastAPI e usar o mesmo Redis.

## Modelo multi-escola

Cada escola é um tenant. Todas ficam no mesmo banco, e toda tabela de dados de escola tem uma coluna `escola_id`. É o modelo mais simples de operar e o que a maioria dos SaaS usa no começo.

| Modelo | Como funciona | Quando usar |
| --- | --- | --- |
| **Banco compartilhado + `escola_id` (escolhido)** | Uma tabela para todas as escolas, filtrada por `escola_id` | Dezenas a milhares de escolas, mesmo esquema para todas |
| Schema por escola | Um schema Postgres por escola | Poucas escolas que exigem isolamento forte |
| Banco por escola | Um banco inteiro por escola | Contrato exige dados fisicamente separados |

### Três camadas de isolamento

1. **Aplicação:** todo endpoint de dados de escola recebe a escola ativa pela dependência `get_tenant` (ou `require("acao")`, que a inclui). Nenhuma query de dados de escola roda sem ela.
2. **Banco (RLS):** a API conecta com o usuário Postgres `ai_teacher_api`, sem `BYPASSRLS`. A cada transação a sessão executa `set_config('app.escola_id', <id>, true)` (equivalente a `SET LOCAL`), e as policies só mostram linhas daquela escola. Se um filtro for esquecido no código, o banco bloqueia.
3. **RAG:** a busca vetorial filtra por `escola_id` e `disciplina_id` antes de ordenar por similaridade. Um aluno nunca recebe trecho de material de outra escola ou disciplina.

O teste [`backend/tests/test_isolamento.py`](../../backend/tests/test_isolamento.py) garante as camadas 1 e 2: cria duas escolas e confere que nenhuma requisição enxerga dados da outra, mesmo com uma query sem `WHERE`.

### Como a escola é identificada

- **Subdomínio:** `utfpr.aivo.app`, `ifpr.aivo.app`. O `hooks.server.ts` do SvelteKit lê o subdomínio e o proxy repassa ao FastAPI no header `X-Escola-Slug`. No dev, `utfpr.localhost:5173` funciona igual; sem subdomínio vale `ESCOLA_PADRAO`.
- **Sessão:** o access token JWT leva `sub` (usuário), `esc` (escola ativa) e `papel`. A API confere se a escola do header é a mesma do token.
- **Usuário em várias escolas:** um professor pode dar aula em duas instituições. O login é global (um e-mail, uma senha), e a escola ativa é trocada gerando um novo access token. Sem escola ativa, a policy `membro_proprio` deixa o usuário ver só os próprios vínculos em `escola_membros`.
- **Superadmin:** flag `is_superadmin` no usuário (claim `sa` no token). Só ele cria escolas e acessa o painel global em `admin.aivo.app` (subdomínio reservado, sem escola). As rotas de superadmin usam `get_admin_db`, conexão com o dono das tabelas, que ignora o RLS.

### Papéis dentro de uma escola

| Papel | Pode |
| --- | --- |
| `admin` | Gerenciar membros, disciplinas e configurações da escola; ver estatísticas de todas as disciplinas |
| `professor` | Criar tutores das suas disciplinas, enviar materiais, ver estatísticas e dúvidas das suas disciplinas |
| `aluno` | Conversar com o tutor das disciplinas em que está matriculado e ver o próprio histórico |

Permissões ficam em três camadas:

- [`core/permissions.py`](../../backend/app/core/permissions.py): mapa de papel para ações, checado na rota com `Depends(require("material:criar"))`.
- `policies.py` de cada módulo: checagem que depende do recurso ("este professor dá aula **nesta** disciplina?").
- **Banco (escrita por papel):** a migration [`0006_politicas_por_papel.py`](../../backend/alembic/versions/0006_politicas_por_papel.py) acrescenta policies RLS `RESTRICTIVE` de INSERT, UPDATE e DELETE, somadas ao `tenant_isolation`. Se uma rota esquecer a checagem, o banco recusa mesmo assim: o aluno não altera tutor, material, trechos, disciplina, membros, convites nem matrícula (nem readmite a si mesmo), e só escreve nas próprias conversas; o professor só escreve nas disciplinas a que foi atribuído; tutor só o professor da disciplina configura. A tabela completa está no docstring da migration.

Na camada do banco o papel **não vem do token**: as funções `rls_papel()`, `rls_professor_da()`, `rls_aluno_de()` e `rls_dono_da_conversa()` (`security definer`) leem `escola_membros`, `disciplina_professores`, `matriculas` e `conversas` para o usuário em `app.usuario_id`. Membro desativado perde a escrita na hora, mesmo com access token válido. Leitura continua só com o isolamento por escola.

**Contexto de sistema:** escola ativa sem usuário (`app.usuario_id` vazio) passa nas policies de papel. É o que usam o worker de materiais e os fluxos públicos que criam o vínculo antes de o usuário pertencer à escola (aceite de convite, entrada com código). Rota autenticada sempre passa por `get_tenant`, que define o usuário; não chame `definir_escola_ativa` sem usuário fora desses casos.

Tabela nova com dados de escola ganha, além do `tenant_isolation`, as policies `papel_insert`, `papel_update` e `papel_delete` e um caso em [`backend/tests/test_politicas_papel.py`](../../backend/tests/test_politicas_papel.py). Lembre que `SELECT ... FOR UPDATE` também passa pelo USING da policy de UPDATE.

Uma tabela de permissões no banco só vale a pena se cada escola precisar criar papéis próprios.

## Arquitetura completa

A API não guarda estado em memória: sessão fica em cookie, filas e contadores no Redis, arquivos no storage e dados no Postgres. Por isso qualquer instância atende qualquer escola, e escalar é só subir mais instâncias atrás do balanceador.

```
                 ┌──────────────────────────────┐
  Navegador ───▶ │ SvelteKit (BFF)              │
     │           │ subdomínio, cookies, proxy   │
     │           └──────────────┬───────────────┘
     │                          ▼
     │                ┌───────────────────┐
     │                │   Load balancer   │
     │                └────┬─────────┬────┘
     │                     ▼         ▼
     │              ┌──────────┐ ┌──────────┐        ┌──────────┐
     │              │ FastAPI 1│ │ FastAPI 2│  ...   │  Worker  │
     │              └────┬─────┘ └────┬─────┘        └────┬─────┘
     │                   └──────┬─────┴───────────────────┘
     │          ┌───────────────┼────────────────┬─────────────────┐
     │          ▼               ▼                ▼                 ▼
     │   ┌────────────┐  ┌────────────┐  ┌──────────────┐  ┌───────────────┐
     └─▶ │ Storage S3 │  │   Redis    │  │ Postgres +   │  │ LLM e         │
 upload  └────────────┘  └────────────┘  │ pgvector     │  │ embeddings    │
 direto                                  └──────────────┘  └───────────────┘
```

O navegador só fala com o SvelteKit, exceto no upload, que vai direto ao storage. A API e o worker acessam os mesmos serviços de dados.

| Componente | Papel | Por que existe |
| --- | --- | --- |
| SvelteKit (BFF) | Renderiza as telas, guarda a sessão em cookie, descobre a escola pelo subdomínio e repassa tudo ao FastAPI | Front e API ficam em domínios diferentes; o BFF evita cookies de terceiros e esconde a API do navegador |
| Load balancer | Distribui as requisições entre as instâncias da API e tira do ar a que falhar no `/health` | Permite várias instâncias e deploy sem parada |
| FastAPI (N instâncias) | Auth, tenant, permissões, regras de negócio, busca no RAG e streaming das respostas | Uma instância só vira gargalo e ponto único de falha |
| Worker (arq) | Processa materiais (extração, chunking, embeddings) e envia e-mails | Um PDF grande leva minutos; fora da requisição não trava a API nem estoura timeout |
| Redis | Fila do worker, storage do slowapi, contador de mensagens por aluno por dia | Com várias instâncias, limite e fila precisam ficar num lugar compartilhado |
| Postgres + pgvector | Todos os dados, os embeddings e o RLS por escola | Um banco só para dados e vetores simplifica filtros e backup |
| Storage S3 | Arquivos originais em `escolas/{escola_id}/materiais/{id}.{ext}` | Banco não é lugar de arquivo; o storage aceita upload direto do navegador |
| LLM e embeddings | Gera as respostas e os vetores, por API compatível com OpenAI | Trocar de provedor é trocar `LLM_BASE_URL` |
| Sentry e Langfuse | Erros da aplicação; prompt, trechos, tokens e custo de cada resposta | Sem isso não dá para saber por que o tutor respondeu algo errado |

## Fluxos principais

### Login

1. O aluno abre `utfpr.aivo.app/login` e envia e-mail e senha para a rota de servidor do SvelteKit.
2. O SvelteKit repassa para `POST /auth/login` no FastAPI, com o header `X-Escola-Slug: utfpr`.
3. O FastAPI aplica o rate limit (slowapi com storage no Redis, 5 tentativas por minuto por IP e e-mail), confere a senha com Argon2 e confere se o usuário é membro ativo da escola.
4. Gera o access token (15 min, com `sub`, `esc` e `papel`) e o refresh token (7 dias, aleatório, salvo como hash em `sessoes`).
5. O SvelteKit grava os dois em cookies `httpOnly`, `Secure`, `SameSite=Lax` no domínio do front (`aivo_access` e `aivo_refresh`).
6. Quando o access token vence, o `hooks.server.ts` chama `POST /auth/refresh`, que troca o refresh token por um novo par e revoga o antigo (rotação). Um token já trocado que volta dentro de `REFRESH_REUSO_TOLERANCIA_SEGUNDOS` (corrida entre abas) só é recusado; depois desse prazo é tratado como roubo e todas as sessões do usuário são revogadas.

### Chat com RAG em streaming

1. O aluno envia a pergunta. O SvelteKit repassa para `POST /disciplinas/{id}/conversas/{id}/mensagens`.
2. O FastAPI define o tenant, confere a matrícula do aluno e aplica o limite de mensagens por aluno por dia (contador no Redis).
3. Salva a mensagem do aluno em `mensagens`.
4. Gera o embedding da pergunta e busca os trechos mais próximos em `chunks`, filtrando por `escola_id` e `disciplina_id` (top 6 por similaridade de cosseno).
5. Monta o prompt: instruções pedagógicas da plataforma + configuração do tutor da disciplina + trechos com a fonte de cada um + últimas mensagens da conversa + pergunta.
6. Chama o LLM com `stream=True` e devolve os tokens por SSE, com o header `X-Accel-Buffering: no`. O proxy do SvelteKit repassa o stream sem esperar o fim.
7. Ao terminar, salva a resposta em `mensagens` com as fontes citadas, o modelo usado e os tokens consumidos, e envia o trace para o Langfuse.

### Upload e ingestão de material

1. O professor escolhe o arquivo. O front pede `POST /materiais/upload-url`, e a API devolve uma URL pré-assinada do storage (`core/storage.gerar_url_upload`).
2. O navegador envia o arquivo direto para o storage, sem passar pela API. Isso evita estourar o limite de tamanho e o timeout do proxy.
3. O front confirma com `POST /materiais`. A API confere que o arquivo chegou (`info_arquivo`), cria o registro com `status = 'pendente'` e enfileira a tarefa `processar_material` (`core/redis.enfileirar`).
4. O worker pega a tarefa, baixa o arquivo, extrai o texto com PyMuPDF (`pymupdf4llm`, que gera markdown e preserva títulos e código) e divide em trechos de cerca de 800 tokens com sobreposição de 100.
5. Gera os embeddings em lotes, grava em `chunks` e marca o material como `pronto` (ou `erro`, com a mensagem).
6. O front acompanha o status por polling em `GET /materiais/{id}` a cada 3 segundos até o material ficar pronto.

## Modelagem do banco

São 14 tabelas, criadas pela migration [`0001_schema_inicial.py`](../../backend/alembic/versions/0001_schema_inicial.py). As globais (`usuarios`, `escolas`, `sessoes`, `tokens_email`) não têm RLS; todas as outras têm `escola_id` e ficam sob RLS. Estatísticas e dificuldade da matéria não são tabelas: saem de consultas sobre `mensagens` (view `estatisticas_disciplina`).

| Tabela | Guarda |
| --- | --- |
| `usuarios` | Conta global: e-mail, hash da senha, flag de superadmin |
| `escolas` | Tenant: nome, slug do subdomínio, plano e limites |
| `escola_membros` | Papel do usuário em cada escola (admin, professor, aluno) |
| `convites` | Convites por e-mail para entrar numa escola com um papel |
| `sessoes` | Refresh tokens (hash), para revogar sessões |
| `tokens_email` | Tokens de verificação de e-mail e recuperação de senha |
| `disciplinas` | As matérias de cada escola |
| `disciplina_professores` | Professores responsáveis por cada disciplina |
| `matriculas` | Alunos de cada disciplina |
| `tutores` | Configuração do sósia de IA de cada disciplina |
| `materiais` | Arquivos enviados (slides, apostilas, listas, provas) e status da ingestão |
| `chunks` | Trechos dos materiais com embedding (`vector(1024)`, bge-m3) e índice de texto |
| `conversas` | Conversas do aluno com o tutor |
| `mensagens` | O histórico: perguntas, respostas, fontes, tokens e avaliação |

Perguntas por aluno, respostas sem fonte e avaliações negativas juntas formam o indicador de dificuldade da matéria. Muitas respostas sem fonte indicam material faltando, e o professor vê isso no painel.

Detalhes que a migration resolve:

- **`nullif` nas policies:** depois de um `SET LOCAL`, uma conexão reaproveitada do pool volta com `''` (e não `NULL`) na variável, e `''::uuid` dá erro. As policies usam `nullif(current_setting('app.escola_id', true), '')::uuid`.
- **Escola ativa após `commit`:** `SET LOCAL` vale só até o fim da transação. A sessão guarda a escola em `session.info` e um listener do SQLAlchemy a reaplica no começo de cada transação ([`database/session.py`](../../backend/app/database/session.py)).
- **Permissões para tabelas futuras:** `alter default privileges` dá ao `ai_teacher_api` acesso às tabelas criadas por migrations seguintes.
- **Senha do `ai_teacher_api`:** vem de `API_DB_PASSWORD` no momento da migration.

Para trocar o modelo de embeddings por um de outra dimensão (ex.: `text-embedding-3-small`, 1536), crie uma migration nova alterando a coluna e reprocesse os materiais.

## Ambiente local completo

Um comando sobe a arquitetura inteira: Nginx como load balancer na frente de duas réplicas da API, worker, Redis, Postgres com pgvector e RustFS como storage. A migration roda antes da API subir.

```bash
docker compose -f infra/docker-compose.yml up -d --build
```

| Serviço | Endereço no host |
| --- | --- |
| API (via Nginx) | `http://localhost:8001` |
| Postgres | `localhost:5433` (5433 para não conflitar com um Postgres instalado na máquina) |
| Redis | `localhost:6379` |
| Storage S3 | `http://localhost:9000`, painel em `http://localhost:9001` (`aivo` / `aivo12345`) |
| E-mail (Mailpit) | SMTP em `localhost:1025`, caixa de entrada em `http://localhost:8025` |

O SvelteKit roda fora do Docker com `npm run dev`, apontando `API_URL` para `http://localhost:8001`. Para ver o balanceamento, rode `docker compose -f infra/docker-compose.yml logs -f lb` e faça algumas requisições: o `upstream=` alterna entre as réplicas. Para testar com mais instâncias: `--scale api=3` (o Nginx reconsulta o DNS a cada 10 s e inclui a nova réplica sozinho).

Arquivos:

- [`backend/Dockerfile`](../../backend/Dockerfile): uma imagem para API, worker e migrations.
- [`infra/docker-compose.yml`](../../infra/docker-compose.yml): todos os serviços. O Ollama continua rodando fora do Docker (`host.docker.internal:11434`).
- [`infra/nginx/nginx.conf`](../../infra/nginx/nginx.conf): load balancer, com buffer desligado e timeout longo na rota de streaming.

> A imagem oficial do MinIO deixou de ser publicada no Docker Hub, por isso o storage local é o RustFS, também compatível com S3. O código só fala S3 (boto3), então trocar de storage é trocar as variáveis `S3_*`.

## Deploy em produção

Em produção, cada peça do ambiente local é trocada por um serviço gerenciado. O load balancer deixa de ser um Nginx próprio e passa a ser o do Render.

| Peça local | Produção | Observação |
| --- | --- | --- |
| SvelteKit (`npm run dev`) | Vercel | Domínio curinga `*.aivo.app` (exige os nameservers do domínio na Vercel) |
| Nginx | Load balancer do Render | Automático ao usar 2 ou mais instâncias |
| `api` × 2 | Render Web Service | Plano pago para não hibernar; `numInstances: 2` |
| `worker` | Render Background Worker | Mesma imagem, outro comando |
| Redis | Render Key Value | Fila do arq, rate limit, contadores |
| Postgres + pgvector | Supabase | Conexão pelo pooler em modo transação (porta 6543) |
| RustFS | Cloudflare R2 | Compatível com S3, sem custo de saída de dados |

Blueprint do Render: [`infra/render.yaml`](../../infra/render.yaml).

Cuidados que valem para produção:

- **Pooler do Supabase:** em modo transação não há prepared statements entre requisições. Defina `DATABASE_DISABLE_PREPARED_STATEMENTS=true` (vira `prepare_threshold=None` no psycopg). A escola ativa funciona porque vale só dentro da transação.
- **Streaming na Vercel:** a rota `api/[...caminho]` devolve o `response.body` do FastAPI direto, sem esperar o fim, e tem `maxDuration` maior que a resposta mais longa (`export const config = { maxDuration: 60 }`).
- **Chave interna:** como tudo passa pelo SvelteKit, o FastAPI só aceita chamadas com o header `X-Internal-Key` (variável `INTERNAL_KEY` igual nos dois lados). Em produção o backend se recusa a subir sem ela e sem um `JWT_SECRET` forte.
- **CORS do R2:** liberar `PUT` e `GET` a partir do domínio do front, para o upload direto.

## Ordem de implementação

Cada fase termina com algo funcionando de ponta a ponta. As peças de escala (load balancer, réplicas, worker) já estão no compose desde a base, mas só passam a ter tráfego real a partir da fase 4.

1. ✅ **Base local:** `docker-compose` com Postgres, Redis e storage; FastAPI com `/health`; migration inicial; SvelteKit com o proxy `api/[...caminho]`; `get_tenant` + RLS + teste de isolamento; Nginx com 2 réplicas; worker.
2. **Auth e escolas** (em andamento): ✅ login, refresh com rotação, logout e `/auth/me` no backend; ✅ tela de login, renovação da sessão e áreas por papel no SvelteKit; ✅ superadmin cria a escola e convida o primeiro admin (`POST /superadmin/escolas`, e-mail por SMTP pelo worker); ✅ aceite do convite com criação da conta no backend (`POST /auth/convites/consultar` e `/aceitar`); ✅ admin convida professores e alunos em lista, vê a situação dos convites e reenvia (`/escolas/convites`); ✅ admin lista, desativa e reativa membros (`/escolas/membros`); ✅ recuperação de senha e verificação de e-mail no backend (`/auth/senha/*`, `/auth/email/*`); ✅ tela de aceite do convite (`/convite/[token]`); falta as telas do superadmin, dos convites e membros do admin, de redefinir senha e de verificar e-mail.
3. **Disciplinas e tutor** (backend feito): ✅ CRUD de disciplinas, arquivar e desarquivar, professores atribuídos (`/disciplinas`); ✅ código e senha de acesso, fechar entradas, lista de alunos com remover e readmitir (`/disciplinas/{id}/acesso`, `/alunos`); ✅ aluno entra com código e senha, criando a conta no mesmo passo (`/disciplinas/entrar`, `/auth/disciplina/cadastrar` e `/entrar`); ✅ configuração do tutor com aviso de não liberado (`/disciplinas/{id}/tutor`); falta as telas de disciplinas, alunos e tutor e a importação por CSV (Desejável).
4. **Materiais e worker** (backend feito): ✅ upload pré-assinado direto para o storage, confirmação, repetido e substituição (`/disciplinas/{id}/materiais`); ✅ tarefa `processar_material` no arq com PyMuPDF, trechos de ~800 tokens por página, embeddings e novas tentativas; ✅ remoção com trechos e arquivo; ✅ worker roda também no Windows; falta a tela de materiais com barra de progresso, DOCX/PPTX/código (Desejável) e recuperar material que fica em "processando" se o worker cair.
5. **Chat** (backend feito): ✅ busca vetorial filtrada por escola e disciplina, prompt com regras e fontes, continuação ou assunto novo com reescrita, SSE pela API; ✅ histórico com "material removido", avaliação, tentar de novo, limite diário por escola e área de teste do professor (`/disciplinas/{id}/conversas`, `/teste/conversas`); falta a tela do chat, o SSE pelo Nginx e pelo SvelteKit, retomar conversas como tela própria (Desejável) e abrir o trecho do PDF (Desejável).
6. **Painéis** (backend feito): ✅ painel da disciplina sem identificar o aluno (`/disciplinas/{id}/painel`); ✅ uso de tokens por escola para o superadmin (`/superadmin/uso`); ✅ retenção das conversas de disciplinas arquivadas no worker e exclusão da conta (`/auth/conta/excluir`); ✅ jornada ponta a ponta em `tests/test_jornada.py`; falta as telas dos painéis e o painel da escola para o admin (Desejável).
7. **Produção:** Render (API, worker, Key Value), Supabase, R2, Vercel com subdomínios; Sentry e Langfuse.
8. **Piloto:** Lógica de Programação na UTFPR; depois, segunda escola para validar o multi-tenant de verdade.
9. **Evoluções de RAG:** busca híbrida (a coluna `tsv` já existe), reescrita da pergunta, reranking, avaliação com Ragas.
