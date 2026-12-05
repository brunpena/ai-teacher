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

## Stack

| Camada | Tecnologia |
|---|---|
| Front-end | SvelteKit, TypeScript |
| Back-end | Python, FastAPI, Uvicorn, Pydantic |
| Banco de dados | PostgreSQL + pgvector (Supabase) |
| ORM e migrations | SQLAlchemy / SQLModel, Alembic |
| Autenticação | Própria: Argon2, PyJWT, cookies httpOnly |
| Rate limiting | slowapi |
| E-mails | Resend |
| Leitura de documentos | PyMuPDF / Docling |
| Embeddings | Modelo multilíngue (ex.: BGE-M3 ou text-embedding-3-small) |
| LLM | Qualquer API compatível com OpenAI (Ollama local, OpenAI, OpenRouter...) via SDK `openai` |
| Streaming | Server-Sent Events (SSE) |
| Avaliação (futuro) | Ragas, Langfuse |
| Deploy | Vercel (front), Render (back) |

## Estrutura do repositório

```
professor-ia/
├── backend/
│   ├── app/
│   │   ├── main.py            # Inicialização do FastAPI
│   │   ├── core/              # Configurações, segurança, dependências
│   │   ├── auth/              # Registro, login, tokens, papéis
│   │   ├── models/            # Tabelas (SQLAlchemy/SQLModel)
│   │   ├── schemas/           # Schemas Pydantic
│   │   ├── routers/           # Rotas da API
│   │   ├── services/          # Regras de negócio
│   │   └── rag/
│   │       ├── ingestion/     # Leitura, chunking e embeddings dos materiais
│   │       ├── retrieval/     # Busca vetorial (e híbrida, futuramente)
│   │       ├── generation/    # Prompts e chamada ao LLM
│   │       ├── clients.py     # Clientes das APIs de LLM e embeddings
│   │       └── embeddings.py  # Geração de embeddings
│   ├── alembic/               # Migrations
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── routes/            # Páginas e rotas de servidor (proxy da API)
│   │   ├── lib/               # Componentes e utilitários
│   │   └── hooks.server.ts    # Sessão e repasse de cookies
│   ├── package.json
│   └── .env.example
└── README.md
```

## Como rodar localmente

### Pré-requisitos
- Python 3.11+
- Node.js 20+
- Um banco Postgres com a extensão `pgvector` (ex.: projeto no Supabase)

### 1. Banco de dados

No SQL Editor do Supabase (ou no seu Postgres), ative a extensão:

```sql
create extension if not exists vector;
```

### 2. Back-end

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # preencha as variáveis
alembic upgrade head
uvicorn app.main:app --reload
```

A API sobe em `http://localhost:8000` e a documentação interativa em `http://localhost:8000/docs`.

### 3. Front-end

```bash
cd frontend
npm install
cp .env.example .env             # preencha as variáveis
npm run dev
```

O front sobe em `http://localhost:5173`.

## Variáveis de ambiente

### Back-end (`backend/.env`)

| Variável | Descrição |
|---|---|
| `DATABASE_URL` | String de conexão do Postgres |
| `JWT_SECRET` | Segredo para assinar os tokens |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Validade do access token (ex.: `15`) |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Validade do refresh token (ex.: `7`) |
| `LLM_BASE_URL` | URL da API compatível com OpenAI (ex.: `http://localhost:11434/v1` para o Ollama) |
| `LLM_API_KEY` | Chave da API do LLM (no Ollama, qualquer valor, ex.: `ollama`) |
| `LLM_MODEL` | Modelo usado na geração das respostas (ex.: `qwen3.5:4b`) |
| `EMBEDDING_BASE_URL` | URL da API de embeddings (vazio = usa `LLM_BASE_URL`) |
| `EMBEDDING_API_KEY` | Chave da API de embeddings (vazio = usa `LLM_API_KEY`) |
| `EMBEDDING_MODEL` | Modelo de embeddings (ex.: `bge-m3`) |
| `RESEND_API_KEY` | Chave do Resend para envio de e-mails |
| `FRONTEND_URL` | URL do front (CORS e links nos e-mails) |

### Front-end (`frontend/.env`)

| Variável | Descrição |
|---|---|
| `API_URL` | URL do FastAPI, usada **apenas no servidor** do SvelteKit |

> Nunca faça commit dos arquivos `.env`. Use os `.env.example` como referência.

## Autenticação

A autenticação é implementada no próprio código, sem provedores externos:

- **Senhas** com hash **Argon2**.
- **Access token** JWT de curta duração e **refresh token** de longa duração, armazenado no banco para permitir revogação de sessões.
- Tokens guardados em **cookies `httpOnly` e `Secure`**, fora do alcance do JavaScript.
- **Controle de acesso por papéis** (admin, professor, aluno) com dependências do FastAPI em cada rota.
- **Limite de tentativas** de login com slowapi.
- **Verificação de e-mail** e **recuperação de senha** via Resend.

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
| Back-end | Render | Web service com `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Banco | Supabase | Postgres + pgvector |

> No plano gratuito do Render, o serviço pode hibernar após um período sem acesso, e a primeira requisição depois disso fica mais lenta.

## Roadmap

- [ ] Estrutura inicial do repositório (back-end e front-end)
- [ ] Modelagem do banco e migrations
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

## Stack

| Layer | Technology |
|---|---|
| Front end | SvelteKit, TypeScript |
| Back end | Python, FastAPI, Uvicorn, Pydantic |
| Database | PostgreSQL + pgvector (Supabase) |
| ORM and migrations | SQLAlchemy / SQLModel, Alembic |
| Authentication | Custom: Argon2, PyJWT, httpOnly cookies |
| Rate limiting | slowapi |
| Email | Resend |
| Document parsing | PyMuPDF / Docling |
| Embeddings | Multilingual model (e.g. BGE-M3 or text-embedding-3-small) |
| LLM | Any OpenAI-compatible API (local Ollama, OpenAI, OpenRouter...) via the `openai` SDK |
| Streaming | Server-Sent Events (SSE) |
| Evaluation (future) | Ragas, Langfuse |
| Deployment | Vercel (front end), Render (back end) |

## Repository structure

```
professor-ia/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI entry point
│   │   ├── core/              # Settings, security, dependencies
│   │   ├── auth/              # Sign-up, login, tokens, roles
│   │   ├── models/            # Tables (SQLAlchemy/SQLModel)
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── routers/           # API routes
│   │   ├── services/          # Business logic
│   │   └── rag/
│   │       ├── ingestion/     # Parsing, chunking and embedding materials
│   │       ├── retrieval/     # Vector search (hybrid search later)
│   │       ├── generation/    # Prompts and LLM calls
│   │       ├── clients.py     # LLM and embeddings API clients
│   │       └── embeddings.py  # Embedding generation
│   ├── alembic/               # Migrations
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── routes/            # Pages and server routes (API proxy)
│   │   ├── lib/               # Components and utilities
│   │   └── hooks.server.ts    # Session and cookie forwarding
│   ├── package.json
│   └── .env.example
└── README.md
```

## Running locally

### Prerequisites
- Python 3.11+
- Node.js 20+
- A Postgres database with the `pgvector` extension (e.g. a Supabase project)

### 1. Database

In the Supabase SQL Editor (or your Postgres), enable the extension:

```sql
create extension if not exists vector;
```

### 2. Back end

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # fill in the variables
alembic upgrade head
uvicorn app.main:app --reload
```

The API runs at `http://localhost:8000`, with interactive docs at `http://localhost:8000/docs`.

### 3. Front end

```bash
cd frontend
npm install
cp .env.example .env             # fill in the variables
npm run dev
```

The front end runs at `http://localhost:5173`.

## Environment variables

### Back end (`backend/.env`)

| Variable | Description |
|---|---|
| `DATABASE_URL` | Postgres connection string |
| `JWT_SECRET` | Secret used to sign tokens |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime (e.g. `15`) |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token lifetime (e.g. `7`) |
| `LLM_BASE_URL` | OpenAI-compatible API URL (e.g. `http://localhost:11434/v1` for Ollama) |
| `LLM_API_KEY` | LLM API key (any value for Ollama, e.g. `ollama`) |
| `LLM_MODEL` | Model used to generate answers (e.g. `qwen3.5:4b`) |
| `EMBEDDING_BASE_URL` | Embeddings API URL (empty = uses `LLM_BASE_URL`) |
| `EMBEDDING_API_KEY` | Embeddings API key (empty = uses `LLM_API_KEY`) |
| `EMBEDDING_MODEL` | Embeddings model (e.g. `bge-m3`) |
| `RESEND_API_KEY` | Resend key for sending emails |
| `FRONTEND_URL` | Front-end URL (CORS and email links) |

### Front end (`frontend/.env`)

| Variable | Description |
|---|---|
| `API_URL` | FastAPI URL, used **only on the SvelteKit server** |

> Never commit `.env` files. Use the `.env.example` files as reference.

## Authentication

Authentication is implemented in the codebase itself, with no external providers:

- **Passwords** hashed with **Argon2**.
- Short-lived JWT **access token** and long-lived **refresh token**, stored in the database so sessions can be revoked.
- Tokens kept in **`httpOnly` and `Secure` cookies**, out of JavaScript's reach.
- **Role-based access control** (admin, teacher, student) using FastAPI dependencies on each route.
- **Login attempt limiting** with slowapi.
- **Email verification** and **password recovery** via Resend.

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
| Back end | Render | Web service with `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Database | Supabase | Postgres + pgvector |

> On Render's free plan, the service may sleep after a period of inactivity, making the first request afterwards slower.

## Roadmap

- [ ] Initial repository structure (back end and front end)
- [ ] Database modeling and migrations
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