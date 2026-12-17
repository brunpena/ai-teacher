# Professor IA

🇧🇷 [Português](#pt) | 🇺🇸 [English](#en)

---

<a id="pt"></a>

## 🇧🇷 Português

Plataforma para que professores criem um **"sósia" de IA**: um tutor que responde dúvidas dos alunos com base no material da própria disciplina (slides, apostilas, listas de exercícios).

O projeto começou a partir de matérias com alto índice de reprovação, como **Lógica de Programação**, e foi pensado para que qualquer professor, de qualquer curso, consiga criar seu tutor sem precisar de conhecimento técnico.

> 🚧 Projeto em desenvolvimento, desenvolvido na UTFPR.

## Sumário

- [Objetivo](#objetivo)
- [Funcionalidades](#funcionalidades)
- [Princípios pedagógicos](#princípios-pedagógicos)
- [Arquitetura](#arquitetura)
- [Stack](#stack)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Como rodar localmente](#como-rodar-localmente)
- [Variáveis de ambiente](#variáveis-de-ambiente)
- [Autenticação](#autenticação)
- [Pipeline de RAG](#pipeline-de-rag)
- [Identidade visual](#identidade-visual)
- [App instalável (PWA)](#app-instalável-pwa)
- [Deploy](#deploy)
- [Roadmap](#roadmap)
- [Autor](#autor)

---

## Objetivo

Oferecer aos alunos um apoio disponível a qualquer hora, fiel ao conteúdo e à linguagem do professor da disciplina, que ajude a **construir o raciocínio** em vez de apenas entregar respostas prontas.

## Funcionalidades

### Professor
- Criar e gerenciar disciplinas
- Enviar materiais (PDF, slides, listas) que alimentam o tutor
- Configurar o comportamento do tutor (tom, nível de ajuda, restrições)
- Acompanhar as dúvidas mais frequentes dos alunos

### Aluno
- Entrar nas disciplinas em que está matriculado
- Conversar com o tutor da disciplina, com respostas em tempo real (streaming)
- Ver de qual material veio cada explicação (citação das fontes)
- Consultar o histórico de conversas

### Administração
- Gerenciar usuários e papéis (admin, professor, aluno)

## Princípios pedagógicos

- **Guiar, não resolver:** o tutor dá dicas, faz perguntas e aponta conceitos, em vez de entregar a solução completa dos exercícios.
- **Fidelidade ao material:** as respostas se baseiam no conteúdo enviado pelo professor, com indicação da fonte.
- **Transparência:** quando o material não cobre a dúvida, o tutor avisa em vez de inventar.

## Arquitetura

```
┌──────────────┐      ┌─────────────────────────┐      ┌──────────────────────────┐
│   Navegador  │ ───▶ │  SvelteKit (Vercel)     │ ───▶ │  FastAPI (Render)        │
│              │ ◀─── │  UI + proxy da API      │ ◀─── │  Auth, RAG, ingestão     │
└──────────────┘      └─────────────────────────┘      └────────────┬─────────────┘
                                                                    │
                                    ┌───────────────────────────────┼──────────────────┐
                                    ▼                               ▼                  ▼
                          ┌───────────────────┐          ┌──────────────────┐  ┌──────────────┐
                          │ Postgres+pgvector │          │ API de embeddings│  │  API do LLM  │
                          │    (Supabase)     │          └──────────────────┘  └──────────────┘
                          └───────────────────┘
```

- O **navegador fala apenas com o SvelteKit**. As rotas de servidor do SvelteKit repassam as chamadas para o FastAPI, mantendo os cookies de sessão no mesmo domínio do front.
- O **FastAPI** concentra a autenticação, as regras de negócio, a ingestão de materiais e o pipeline de RAG.
- O **Supabase** é usado apenas como banco de dados (Postgres + pgvector). Autenticação e storage não dependem dele.
- **Várias escolas** usam o mesmo sistema, cada uma no seu subdomínio (`utfpr.aivo.app`), com os dados separados por Row Level Security no Postgres. A arquitetura completa (load balancer, réplicas da API, worker, Redis, storage S3) está em [docs/arquitetura/multi-escola.md](docs/arquitetura/multi-escola.md).

## Stack

| Camada | Tecnologia |
|---|---|
| Front-end | SvelteKit, TypeScript |
| Back-end | Python, FastAPI, Uvicorn, Pydantic |
| Banco de dados | PostgreSQL + pgvector (Supabase) |
| ORM e migrations | SQLAlchemy 2 (async, psycopg 3), Alembic |
| Fila, cache e rate limit | Redis, arq, slowapi |
| Arquivos | Storage compatível com S3 (RustFS local, Cloudflare R2 em produção) |
| Observabilidade | Sentry, Langfuse, logs JSON |
| Autenticação | Própria: Argon2, PyJWT, cookies httpOnly |
| Rate limiting | slowapi |
| E-mails | SMTP enviado pelo próprio worker (`smtplib`); Mailpit no dev |
| Leitura de documentos | PyMuPDF / Docling |
| Embeddings | Modelo multilíngue (ex.: BGE-M3 ou text-embedding-3-small) |
| LLM | Qualquer API compatível com OpenAI (Ollama local, OpenAI, OpenRouter...) via SDK `openai` |
| Streaming | Server-Sent Events (SSE) |
| Avaliação (futuro) | Ragas, Langfuse |
| Deploy | Vercel (front), Render (API, worker, Redis) |
| Ambiente local | Docker Compose com Nginx como load balancer |

## Estrutura do repositório

```
professor-ia/
├── backend/
│   ├── app/
│   │   ├── main.py            # Inicialização do FastAPI e registro dos routers
│   │   ├── worker.py          # Worker do arq (tarefas em segundo plano)
│   │   ├── modules/           # Um módulo por domínio (auth, users, courses, materials, chat...)
│   │   │   └── <modulo>/      # controller, service, repository, schemas, policies, models
│   │   ├── core/              # Erros, segurança e clientes de IA (core/ai)
│   │   ├── config/            # Configurações lidas do .env
│   │   └── database/          # Engine, sessão e Base dos models
│   ├── alembic/               # Migrations
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── routes/            # Páginas e rotas de servidor (proxy da API)
│   │   ├── componentes/       # ui/ (base) e um diretório por funcionalidade
│   │   ├── hooks/             # Lógica reativa reaproveitável (use-*.svelte.ts)
│   │   ├── store/             # Estado global de UI
│   │   ├── tipos/             # Tipos de domínio
│   │   ├── lib/               # Conectores da API (lib/api), utilitários, estilos
│   │   └── hooks.server.ts    # Sessão e repasse de cookies
│   ├── package.json
│   └── .env.example
├── infra/                     # docker-compose, Nginx (load balancer) e blueprint do Render
├── docs/                      # Arquitetura, IA, identidade visual e registro dos commits
└── README.md
```

Detalhes e modelos de código: [backend](docs/arquitetura/backend.md) e [frontend](docs/arquitetura/frontend.md).

## Como rodar localmente

### Pré-requisitos
- Docker (Docker Desktop no Windows/Mac)
- Python 3.12+ e Node.js 20+
- Ollama com os modelos (ver [docs/ia](docs/ia/README.md)), ou um provedor na nuvem no `.env`

### 1. Infraestrutura (Docker)

```bash
docker compose -f infra/docker-compose.yml up -d --build
```

Sobe Postgres + pgvector (porta 5433), Redis, storage S3 (RustFS), roda as migrations e coloca duas réplicas da API atrás do Nginx em `http://localhost:8001`, além do worker. Detalhes em [docs/arquitetura/multi-escola.md](docs/arquitetura/multi-escola.md#ambiente-local-completo).

### 2. Front-end

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

O front sobe em `http://localhost:5173`. Para entrar como uma escola específica, use o subdomínio: `http://utfpr.localhost:5173`.

### API fora do Docker (opcional)

Para depurar a API com reload, mantenha Postgres, Redis e storage no Docker e rode:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Linux/Mac: source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
cd .. && npm run dev:back       # ou npm run dev para API, worker e front juntos
```

Antes, pare as réplicas do Docker para liberar a porta 8001: `docker compose -f infra/docker-compose.yml stop lb api`.

### Testes

```bash
cd backend
pytest
```

O teste de isolamento entre escolas (`tests/test_isolamento.py`) precisa do Postgres do Docker rodando.

## Variáveis de ambiente

Todas estão descritas, com valores para o ambiente local, em [`backend/.env.example`](backend/.env.example) e [`frontend/.env.example`](frontend/.env.example). As principais:

### Back-end (`backend/.env`)

| Variável | Descrição |
|---|---|
| `DATABASE_URL` | Postgres com o usuário `ai_teacher_api`, sujeito ao RLS |
| `MIGRATIONS_DATABASE_URL` | Postgres com o dono das tabelas, para o Alembic e o superadmin |
| `API_DB_PASSWORD` | Senha que a migration dá ao usuário `ai_teacher_api` |
| `REDIS_URL` | Redis da fila, do rate limit e dos contadores |
| `JWT_SECRET` | Segredo para assinar os tokens (32+ caracteres em produção) |
| `INTERNAL_KEY` | Header secreto que só o SvelteKit envia (obrigatório em produção) |
| `S3_*` | Endpoint, bucket e chaves do storage |
| `LLM_*`, `EMBEDDING_*` | API, chave e modelo do LLM e dos embeddings |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USUARIO`, `SMTP_SENHA`, `SMTP_SEGURANCA` | Servidor SMTP usado pelo worker para enviar e-mails |
| `SENTRY_DSN`, `LANGFUSE_*` | Observabilidade |

### Front-end (`frontend/.env`)

| Variável | Descrição |
|---|---|
| `API_URL` | URL do FastAPI (ou do Nginx), usada **apenas no servidor** do SvelteKit |
| `INTERNAL_KEY` | Igual à do backend |
| `DOMINIO_BASE` | Domínio das escolas (`aivo.app` em produção, `localhost` no dev) |
| `ESCOLA_PADRAO` | Escola usada quando o endereço não tem subdomínio |

> Nunca faça commit dos arquivos `.env`. Use os `.env.example` como referência.

## Autenticação

A autenticação é implementada no próprio código, sem provedores externos:

- **Senhas** com hash **Argon2**.
- **Access token** JWT de curta duração e **refresh token** de longa duração, armazenado no banco para permitir revogação de sessões.
- Tokens guardados em **cookies `httpOnly` e `Secure`**, fora do alcance do JavaScript.
- **Controle de acesso por papéis** (admin, professor, aluno) com dependências do FastAPI em cada rota.
- **Limite de tentativas** de login com slowapi.
- **Verificação de e-mail** e **recuperação de senha** por e-mail, enviado por SMTP pelo worker.

Como o front (Vercel) e o back (Render) ficam em domínios diferentes, todas as chamadas passam pelas rotas de servidor do SvelteKit. Assim os cookies permanecem no domínio do front e não são bloqueados como cookies de terceiros.

## Pipeline de RAG

A primeira versão usa **RAG simples**, implementado sem frameworks, com o código organizado em módulos independentes para facilitar a evolução.

1. **Ingestão:** o professor envia o material → extração do texto → divisão em trechos (chunks) → geração de embeddings → armazenamento no pgvector, vinculado à disciplina.
2. **Busca:** a pergunta do aluno vira um embedding → busca dos trechos mais próximos **apenas no material daquela disciplina**.
3. **Geração:** os trechos encontrados + as instruções pedagógicas do professor + a pergunta vão para o LLM → resposta enviada em streaming, com as fontes.

### Evoluções previstas
- Busca híbrida (semântica + palavra-chave) para termos técnicos
- Reescrita da pergunta antes da busca
- Reranking dos trechos encontrados
- Avaliação contínua da qualidade das respostas

## Identidade visual

A interface usa a marca **aivo** ("Aprenda. Evolua."). Paleta, tipografia, componentes e a origem de cada arquivo estão em [docs/identidade-visual](docs/identidade-visual/README.md).

- Cores e fontes como variáveis CSS: `frontend/src/lib/styles/tokens.css`
- Símbolo vetorial: `frontend/src/lib/assets/brand/aivo-simbolo.svg`

## App instalável (PWA)

O front-end já é um **PWA**: pode ser instalado no celular ou no computador direto pelo navegador.

- `frontend/static/manifest.webmanifest`: nome, cores e ícones do app.
- `frontend/src/service-worker/`: guarda em cache só os arquivos estáticos do build. Páginas, chamadas de `/api/` e streaming sempre vão para a rede. Sem conexão, aparece `offline.html`.

Para testar: `npm run build && npm run preview` dentro de `frontend/` e abra no Chrome ou no Edge. O ícone de instalar aparece na barra de endereço.

## Deploy

| Serviço | Plataforma | Observações |
|---|---|---|
| Front-end | Vercel | SvelteKit com `@sveltejs/adapter-vercel` |
| API | Render | Web service com 2 instâncias atrás do load balancer do Render |
| Worker | Render | Background worker com a mesma imagem (`arq app.worker.WorkerSettings`) |
| Redis | Render | Key Value |
| Banco | Supabase | Postgres + pgvector, pelo pooler em modo transação |
| Arquivos | Cloudflare R2 | Storage compatível com S3 |

Blueprint em [`infra/render.yaml`](infra/render.yaml).

> No plano gratuito do Render, o serviço hiberna após um período sem acesso. Para a API com várias instâncias, use um plano pago.

## Roadmap

- [x] Estrutura inicial do repositório (back-end e front-end)
- [x] Modelagem do banco e migrations
- [x] Base multi-escola: RLS por escola, escola por subdomínio, teste de isolamento
- [x] Ambiente local com Docker: load balancer, 2 réplicas da API, worker, Redis e storage
- [ ] Autenticação completa (registro, login, refresh, logout, papéis)
- [ ] Verificação de e-mail e recuperação de senha
- [ ] Cadastro de disciplinas e matrícula de alunos
- [ ] Upload e ingestão de materiais
- [ ] Chat com RAG e streaming de respostas
- [ ] Citação das fontes nas respostas
- [ ] Configuração do comportamento do tutor pelo professor
- [ ] Piloto com a disciplina de Lógica de Programação
- [ ] Painel de dúvidas frequentes para o professor
- [ ] Técnicas avançadas de RAG (busca híbrida, reescrita, reranking)
- [ ] Avaliação de qualidade (Ragas / Langfuse)
- [ ] Login com conta institucional (Google)
- [x] App instalável (PWA)
- [ ] App nas lojas (Capacitor), se o PWA não bastar

## Autor

**Bruno** · Ciência da Computação, UTFPR · [@brunpena](https://github.com/brunpena)

---

<a id="en"></a>

## 🇺🇸 English

A platform that lets teachers create their own **AI "twin"**: a tutor that answers students' questions based on the course's own material (slides, handouts, exercise lists).

The project started from courses with high failure rates, such as **Programming Logic**, and was designed so that any teacher, from any program, can create their tutor without technical knowledge.

> 🚧 Work in progress, developed at UTFPR (Federal University of Technology – Paraná, Brazil).

---

## Table of contents

- [Goal](#goal)
- [Features](#features)
- [Teaching principles](#teaching-principles)
- [Architecture](#architecture)
- [Stack](#stack-1)
- [Repository structure](#repository-structure)
- [Running locally](#running-locally)
- [Environment variables](#environment-variables)
- [Authentication](#authentication)
- [RAG pipeline](#rag-pipeline)
- [Visual identity](#visual-identity)
- [Installable app (PWA)](#installable-app-pwa)
- [Deployment](#deployment)
- [Roadmap](#roadmap-1)
- [Author](#author)

---

## Goal

Give students support available at any time, faithful to the teacher's content and language, that helps them **build their reasoning** instead of just handing out ready-made answers.

## Features

### Teacher
- Create and manage courses
- Upload materials (PDFs, slides, exercise lists) that feed the tutor
- Configure the tutor's behavior (tone, level of help, restrictions)
- Track students' most frequent questions

### Student
- Join the courses they are enrolled in
- Chat with the course tutor, with real-time (streamed) answers
- See which material each explanation came from (source citations)
- Browse their conversation history

### Administration
- Manage users and roles (admin, teacher, student)

## Teaching principles

- **Guide, don't solve:** the tutor gives hints, asks questions and points to concepts instead of handing over complete exercise solutions.
- **Faithful to the material:** answers are grounded in the content uploaded by the teacher, with the source indicated.
- **Transparency:** when the material doesn't cover a question, the tutor says so instead of making things up.

## Architecture

```
┌──────────────┐      ┌─────────────────────────┐      ┌──────────────────────────┐
│   Browser    │ ───▶ │  SvelteKit (Vercel)     │ ───▶ │  FastAPI (Render)        │
│              │ ◀─── │  UI + API proxy         │ ◀─── │  Auth, RAG, ingestion    │
└──────────────┘      └─────────────────────────┘      └────────────┬─────────────┘
                                                                    │
                                    ┌───────────────────────────────┼──────────────────┐
                                    ▼                               ▼                  ▼
                          ┌───────────────────┐          ┌──────────────────┐  ┌──────────────┐
                          │ Postgres+pgvector │          │  Embeddings API  │  │   LLM API    │
                          │    (Supabase)     │          └──────────────────┘  └──────────────┘
                          └───────────────────┘
```

- The **browser only talks to SvelteKit**. SvelteKit's server routes forward calls to FastAPI, keeping session cookies on the same domain as the front end.
- **FastAPI** handles authentication, business rules, material ingestion and the RAG pipeline.
- **Supabase** is used only as the database (Postgres + pgvector). Authentication and storage do not depend on it.
- **Multiple schools** share the same system, each on its own subdomain (`utfpr.aivo.app`), with data separated by Row Level Security in Postgres. The full architecture (load balancer, API replicas, worker, Redis, S3 storage) is in [docs/arquitetura/multi-escola.md](docs/arquitetura/multi-escola.md) (in Portuguese).

## Stack

| Layer | Technology |
|---|---|
| Front end | SvelteKit, TypeScript |
| Back end | Python, FastAPI, Uvicorn, Pydantic |
| Database | PostgreSQL + pgvector (Supabase) |
| ORM and migrations | SQLAlchemy 2 (async, psycopg 3), Alembic |
| Queue, cache and rate limiting | Redis, arq, slowapi |
| Files | S3-compatible storage (RustFS locally, Cloudflare R2 in production) |
| Observability | Sentry, Langfuse, JSON logs |
| Authentication | Custom: Argon2, PyJWT, httpOnly cookies |
| Rate limiting | slowapi |
| Email | SMTP sent by the worker itself (`smtplib`); Mailpit in dev |
| Document parsing | PyMuPDF / Docling |
| Embeddings | Multilingual model (e.g. BGE-M3 or text-embedding-3-small) |
| LLM | Any OpenAI-compatible API (local Ollama, OpenAI, OpenRouter...) via the `openai` SDK |
| Streaming | Server-Sent Events (SSE) |
| Evaluation (future) | Ragas, Langfuse |
| Deployment | Vercel (front end), Render (API, worker, Redis) |
| Local environment | Docker Compose with Nginx as load balancer |

## Repository structure

```
professor-ia/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI entry point and router registration
│   │   ├── worker.py          # arq worker (background tasks)
│   │   ├── modules/           # One module per domain (auth, users, courses, materials, chat...)
│   │   │   └── <module>/      # controller, service, repository, schemas, policies, models
│   │   ├── core/              # Errors, security and AI clients (core/ai)
│   │   ├── config/            # Settings read from .env
│   │   └── database/          # Engine, session and models Base
│   ├── alembic/               # Migrations
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── routes/            # Pages and server routes (API proxy)
│   │   ├── componentes/       # ui/ (base) and one folder per feature
│   │   ├── hooks/             # Reusable reactive logic (use-*.svelte.ts)
│   │   ├── store/             # Global UI state
│   │   ├── tipos/             # Domain types
│   │   ├── lib/               # API connectors (lib/api), utilities, styles
│   │   └── hooks.server.ts    # Session and cookie forwarding
│   ├── package.json
│   └── .env.example
├── infra/                     # docker-compose, Nginx (load balancer) and Render blueprint
├── docs/                      # Architecture, AI, visual identity and commit log
└── README.md
```

Details and code templates (in Portuguese): [backend](docs/arquitetura/backend.md) and [frontend](docs/arquitetura/frontend.md).

## Running locally

### Prerequisites
- Docker (Docker Desktop on Windows/Mac)
- Python 3.12+ and Node.js 20+
- Ollama with the models (see [docs/ia](docs/ia/README.md)), or a cloud provider in `.env`

### 1. Infrastructure (Docker)

```bash
docker compose -f infra/docker-compose.yml up -d --build
```

Starts Postgres + pgvector (port 5433), Redis and S3 storage (RustFS), runs the migrations and puts two API replicas behind Nginx at `http://localhost:8001`, plus the worker.

### 2. Front end

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

The front end runs at `http://localhost:5173`. To act as a specific school, use its subdomain: `http://utfpr.localhost:5173`.

### API outside Docker (optional)

To debug the API with reload, keep Postgres, Redis and storage in Docker, stop the Docker API (`docker compose -f infra/docker-compose.yml stop lb api`) and run:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Linux/Mac: source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
cd .. && npm run dev:back       # or npm run dev for API, worker and front together
```

### Tests

```bash
cd backend
pytest
```

The school isolation test (`tests/test_isolamento.py`) needs the Docker Postgres running.

## Environment variables

All of them are described, with local values, in [`backend/.env.example`](backend/.env.example) and [`frontend/.env.example`](frontend/.env.example). The main ones:

### Back end (`backend/.env`)

| Variable | Description |
|---|---|
| `DATABASE_URL` | Postgres as the `ai_teacher_api` user, subject to RLS |
| `MIGRATIONS_DATABASE_URL` | Postgres as the table owner, for Alembic and superadmin |
| `API_DB_PASSWORD` | Password the migration gives to `ai_teacher_api` |
| `REDIS_URL` | Redis for the queue, rate limiting and counters |
| `JWT_SECRET` | Secret used to sign tokens (32+ characters in production) |
| `INTERNAL_KEY` | Secret header only SvelteKit sends (required in production) |
| `S3_*` | Storage endpoint, bucket and keys |
| `LLM_*`, `EMBEDDING_*` | API, key and model for the LLM and embeddings |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USUARIO`, `SMTP_SENHA`, `SMTP_SEGURANCA` | SMTP server the worker uses to send emails |
| `SENTRY_DSN`, `LANGFUSE_*` | Observability |

### Front end (`frontend/.env`)

| Variable | Description |
|---|---|
| `API_URL` | FastAPI (or Nginx) URL, used **only on the SvelteKit server** |
| `INTERNAL_KEY` | Same as the back end |
| `DOMINIO_BASE` | Schools' domain (`aivo.app` in production, `localhost` in dev) |
| `ESCOLA_PADRAO` | School used when the address has no subdomain |

> Never commit `.env` files. Use the `.env.example` files as reference.

## Authentication

Authentication is implemented in the codebase itself, with no external providers:

- **Passwords** hashed with **Argon2**.
- Short-lived JWT **access token** and long-lived **refresh token**, stored in the database so sessions can be revoked.
- Tokens kept in **`httpOnly` and `Secure` cookies**, out of JavaScript's reach.
- **Role-based access control** (admin, teacher, student) using FastAPI dependencies on each route.
- **Login attempt limiting** with slowapi.
- **Email verification** and **password recovery** by email, sent over SMTP by the worker.

Since the front end (Vercel) and back end (Render) live on different domains, every call goes through SvelteKit's server routes. This keeps cookies on the front-end domain so they aren't blocked as third-party cookies.

## RAG pipeline

The first version uses **naive RAG**, implemented without frameworks, with code organized into independent modules to make it easy to evolve.

1. **Ingestion:** the teacher uploads material → text extraction → splitting into chunks → embedding generation → storage in pgvector, linked to the course.
2. **Retrieval:** the student's question becomes an embedding → search for the closest chunks **only within that course's material**.
3. **Generation:** retrieved chunks + the teacher's teaching instructions + the question go to the LLM → answer streamed back, with sources.

### Planned improvements
- Hybrid search (semantic + keyword) for technical terms
- Query rewriting before retrieval
- Reranking of retrieved chunks
- Continuous evaluation of answer quality

## Visual identity

The interface uses the **aivo** brand ("Aprenda. Evolua."). Palette, typography, components and where each file comes from are documented in [docs/identidade-visual](docs/identidade-visual/README.md) (in Portuguese).

- Colors and fonts as CSS variables: `frontend/src/lib/styles/tokens.css`
- Vector mark: `frontend/src/lib/assets/brand/aivo-simbolo.svg`

## Installable app (PWA)

The front end is already a **PWA**: it can be installed on phones and desktops straight from the browser.

- `frontend/static/manifest.webmanifest`: app name, colors and icons.
- `frontend/src/service-worker/`: caches only the static build files. Pages, `/api/` calls and streaming always go to the network. When offline, `offline.html` is shown.

To try it: run `npm run build && npm run preview` inside `frontend/` and open it in Chrome or Edge. The install icon shows up in the address bar.

## Deployment

| Service | Platform | Notes |
|---|---|---|
| Front end | Vercel | SvelteKit with `@sveltejs/adapter-vercel` |
| API | Render | Web service with 2 instances behind Render's load balancer |
| Worker | Render | Background worker with the same image (`arq app.worker.WorkerSettings`) |
| Redis | Render | Key Value |
| Database | Supabase | Postgres + pgvector, through the pooler in transaction mode |
| Files | Cloudflare R2 | S3-compatible storage |

Blueprint in [`infra/render.yaml`](infra/render.yaml).

> On Render's free plan, services sleep after a period of inactivity. For a multi-instance API, use a paid plan.

## Roadmap

- [x] Initial repository structure (back end and front end)
- [x] Database modeling and migrations
- [x] Multi-school foundation: per-school RLS, school by subdomain, isolation test
- [x] Local Docker environment: load balancer, 2 API replicas, worker, Redis and storage
- [ ] Full authentication (sign-up, login, refresh, logout, roles)
- [ ] Email verification and password recovery
- [ ] Course creation and student enrollment
- [ ] Material upload and ingestion
- [ ] RAG chat with streamed answers
- [ ] Source citations in answers
- [ ] Teacher-configurable tutor behavior
- [ ] Pilot with the Programming Logic course
- [ ] Frequent-questions dashboard for teachers
- [ ] Advanced RAG techniques (hybrid search, query rewriting, reranking)
- [ ] Quality evaluation (Ragas / Langfuse)
- [ ] Sign-in with institutional account (Google)
- [x] Installable app (PWA)
- [ ] Store app (Capacitor), if the PWA is not enough

## Author

**Bruno** · Computer Science, UTFPR · [@brunpena](https://github.com/brunpena)