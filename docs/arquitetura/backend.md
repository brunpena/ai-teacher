# Arquitetura do backend

Estrutura **obrigatória** do backend (FastAPI). Toda funcionalidade nova entra como um **módulo** em `app/modules/`, sempre com os mesmos arquivos e as mesmas responsabilidades. O desenho do sistema (multi-escola, RLS, worker, storage) está em [multi-escola.md](multi-escola.md).

## Estrutura

```
backend/
├── app/
│   ├── main.py                # Cria o FastAPI, middlewares, handlers de erro, routers dos módulos
│   ├── worker.py              # WorkerSettings do arq: registra as tarefas dos módulos
│   ├── modules/               # Um módulo por domínio
│   │   ├── disciplinas/
│   │   │   ├── __init__.py
│   │   │   ├── controller.py  # Rotas HTTP (APIRouter)
│   │   │   ├── service.py     # Regras de negócio
│   │   │   ├── repository.py  # Acesso ao banco
│   │   │   ├── schemas.py     # Entrada e saída da API (Pydantic)
│   │   │   ├── policies.py    # Quem pode fazer o quê com este recurso
│   │   │   ├── models.py      # Tabelas (SQLAlchemy)
│   │   │   └── tasks.py       # (opcional) tarefas do worker
│   │   ├── auth/
│   │   └── ...
│   ├── core/                  # Código transversal, sem regra de nenhum módulo
│   │   ├── exceptions.py      # AppError, NotFoundError, ForbiddenError... + handler
│   │   ├── security.py        # Argon2, JWT, tokens opacos (refresh, e-mail, convite)
│   │   ├── tenancy.py         # get_claims, get_tenant (escola ativa), require_superadmin
│   │   ├── permissions.py     # Mapa papel -> ações e require("acao")
│   │   ├── rate_limit.py      # slowapi no Redis + contador de tentativas (login, código)
│   │   ├── redis.py           # Cliente Redis e enfileirar() para o worker
│   │   ├── storage.py         # S3: URLs pré-assinadas, download, bucket
│   │   ├── email.py           # agendar_email() (fila) + tarefa enviar_email (SMTP) + link_da_escola()
│   │   ├── observability.py   # Logs JSON, request_id, Sentry, X-Internal-Key
│   │   ├── ordenacao.py       # por_nome(): ordem alfabética do português (collation ICU pt-BR)
│   │   └── ai/                # Clientes de LLM e embeddings (ver docs/ia)
│   ├── config/
│   │   ├── settings.py        # Settings lidas do .env (get_settings())
│   │   └── limits.py          # Limites do sistema com padrão, trocáveis por env (RNF-16)
│   └── database/
│       ├── base.py            # Base declarativa dos models
│       └── session.py         # Engines, get_db (com RLS), get_admin_db (sem RLS), escola ativa
├── alembic/                   # Migrations (rodam com MIGRATIONS_DATABASE_URL)
├── tests/                     # pytest; test_isolamento, test_auth, test_convites, test_convites_admin, test_membros, test_senha_e_email, test_superadmin, test_email, test_disciplinas, test_entrada_codigo, test_tutor, test_materiais, test_chat, test_painel, test_retencao, test_excluir_conta, test_worker, test_jornada (ponta a ponta) e apoio.py
├── Dockerfile                 # Uma imagem para API, worker e migrations
├── requirements.txt
└── requirements-dev.txt
```

### O que vai em cada pasta da raiz

| Pasta | Contém | Não contém |
|---|---|---|
| `modules/` | Tudo que é de um domínio (escolas, disciplinas, materiais, chat) | Código usado por vários módulos |
| `core/` | Segurança, tenant, permissões, Redis, storage, IA, observabilidade | Regra de negócio de um módulo específico |
| `config/` | Leitura de variáveis de ambiente | Lógica |
| `database/` | Engines, sessões, escola ativa, `Base` | Models (ficam em cada módulo) |

## Fluxo de uma requisição

```
HTTP ──▶ controller ──▶ service ──▶ repository ──▶ banco (RLS filtra pela escola ativa)
            │              │
            │              ├──▶ policies       (pode com ESTE recurso? senão ForbiddenError)
            │              ├──▶ core/ai        (LLM, embeddings)
            │              ├──▶ core/storage   (arquivos)
            │              └──▶ core/redis     (enfileirar tarefa no worker)
            │
            ├── Depends(require("acao"))  → autentica, define a escola ativa e checa o papel
            └── schemas                   → valida a entrada e formata a saída
```

A dependência só vai **para baixo**: o controller conhece o service, o service conhece o repository. Nunca o contrário.

## Responsabilidade de cada arquivo

| Arquivo | Faz | Não faz |
|---|---|---|
| `controller.py` | Declara rotas, recebe schemas, injeta `require(...)` e `get_db`, define status code e `response_model` | Regra de negócio, SQL |
| `service.py` | Regras de negócio, orquestra repositories, chama policies, `core/ai`, `core/storage`, `core/redis`; controla a transação (`commit`) | Importar FastAPI, montar resposta HTTP, escrever SQL |
| `repository.py` | Consultas e escritas nas tabelas **do próprio módulo** | Decidir regras, levantar erro de negócio |
| `schemas.py` | Modelos Pydantic de entrada (`DisciplinaCriar`, `DisciplinaAtualizar`) e saída (`DisciplinaOut`) | Acessar banco |
| `policies.py` | Funções puras de autorização sobre um recurso: recebem quem age (`Tenant`) e o recurso | Acessar banco, depender de request |
| `models.py` | Classes SQLAlchemy herdando de `app.database.Base`, espelhando as tabelas da migration | Validação de API, regra de negócio |
| `tasks.py` | Funções `async def tarefa(ctx, ...)` executadas pelo worker; abrem a própria sessão | Ser chamadas direto pela API (a API só enfileira) |

## Multi-escola: regras do dia a dia

1. **Rota de dados de escola sempre recebe o tenant**: `tenant: Tenant = Depends(require("acao"))` (ou `get_tenant` quando qualquer papel serve). Isso define a escola ativa na sessão do `get_db` da mesma requisição.
2. **Toda tabela nova com dados de escola** tem `escola_id not null`, entra no RLS (policy `tenant_isolation` na migration) e ganha uma rota em `ROTAS_POR_ESCOLA` no `tests/test_isolamento.py`.
3. **Ao inserir**, o service preenche `escola_id = tenant.escola_id`. O RLS recusa o insert de outra escola (`with check`).
4. **`get_admin_db` (ignora o RLS)** só em rotas de superadmin (`Depends(require_superadmin)`) e em tarefas que atravessam escolas. Nunca numa rota comum. Única exceção: a exclusão da própria conta (`POST /auth/conta/excluir`, RNF-05), que abre a sessão sem RLS dentro do `AuthService` para apagar os dados do usuário em todas as escolas.
5. **Tarefas do worker** recebem `escola_id` como argumento e chamam `definir_escola_ativa(session, escola_id)` antes de qualquer query.
6. **Papel x recurso**: `require("material:criar")` responde "professor pode criar material?"; a policy do módulo responde "este professor dá aula nesta disciplina?". As duas são necessárias.

## Modelo de módulo

Exemplo com `disciplinas`. Copie e adapte ao criar um módulo novo.

### `models.py`

```python
import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Disciplina(Base):
    __tablename__ = "disciplinas"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, server_default=func.gen_random_uuid())
    escola_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("escolas.id"))
    nome: Mapped[str]
    codigo: Mapped[str | None]
    periodo: Mapped[str | None]
    descricao: Mapped[str | None]
    arquivada: Mapped[bool] = mapped_column(server_default="false")
    criado_por: Mapped[uuid.UUID] = mapped_column(ForeignKey("usuarios.id"))
    criado_em: Mapped[datetime] = mapped_column(server_default=func.now())
```

As tabelas são criadas pelas migrations; o model só as descreve para o código. Ao mudar uma tabela, crie a migration (`alembic revision --autogenerate -m "..."`, revisando o resultado) e ajuste o model.

### `schemas.py`

```python
import uuid

from pydantic import BaseModel, ConfigDict, Field

from app.core.validadores import Texto, TextoOpcional


class DisciplinaCriar(BaseModel):
    nome: Texto = Field(min_length=2, max_length=120)  # aparado antes de conferir o tamanho
    codigo: TextoOpcional = None  # aparado; vazio vira None
    periodo: TextoOpcional = None


class DisciplinaAtualizar(BaseModel):
    nome: TextoOpcional = Field(default=None, min_length=2, max_length=120)
    descricao: TextoOpcional = None


class DisciplinaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    nome: str
    codigo: str | None
    periodo: str | None
    arquivada: bool
```

Limpeza que se repete em vários campos não vira `field_validator` em cada schema: use os tipos de `app/core/validadores.py` (`Texto`, `TextoOpcional`, `Email`, `EmailDigitado`) ou crie um tipo `Annotated` novo lá.

### `repository.py`

```python
import uuid

from sqlalchemy import select

from app.database.repository import RepositorioBase
from app.modules.disciplinas.models import Disciplina


class DisciplinaRepository(RepositorioBase):
    # RepositorioBase guarda a sessão em self.db e dá commit() e rollback() ao service

    async def obter(self, disciplina_id: uuid.UUID) -> Disciplina | None:
        return await self.db.get(Disciplina, disciplina_id)

    async def listar_ativas(self) -> list[Disciplina]:
        # Sem filtro de escola_id: o RLS já limita à escola ativa
        resultado = await self.db.scalars(
            select(Disciplina).where(Disciplina.arquivada.is_(False)).order_by(Disciplina.nome)
        )
        return list(resultado)

    async def adicionar(self, disciplina: Disciplina) -> Disciplina:
        self.db.add(disciplina)
        await self.db.flush()
        await self.db.refresh(disciplina)
        return disciplina
```

### `policies.py`

```python
from app.core.exceptions import ForbiddenError
from app.core.tenancy import Tenant


def pode_editar(tenant: Tenant, professores_da_disciplina: set) -> bool:
    return tenant.papel == "admin" or tenant.usuario_id in professores_da_disciplina


def garantir_pode_editar(tenant: Tenant, professores_da_disciplina: set) -> None:
    if not pode_editar(tenant, professores_da_disciplina):
        raise ForbiddenError("Você não é professor desta disciplina.", code="NAO_E_PROFESSOR")
```

### `service.py`

```python
import uuid

from app.core.exceptions import NotFoundError
from app.core.tenancy import Tenant
from app.modules.disciplinas.models import Disciplina
from app.modules.disciplinas.repository import DisciplinaRepository
from app.modules.disciplinas.schemas import DisciplinaCriar


class DisciplinaService:
    def __init__(self, repository: DisciplinaRepository):
        self.repository = repository

    async def obter(self, disciplina_id: uuid.UUID) -> Disciplina:
        disciplina = await self.repository.obter(disciplina_id)
        if not disciplina:  # de outra escola também cai aqui: o RLS esconde
            raise NotFoundError("Disciplina não encontrada.")
        return disciplina

    async def listar(self) -> list[Disciplina]:
        return await self.repository.listar_ativas()

    async def criar(self, tenant: Tenant, dados: DisciplinaCriar) -> Disciplina:
        disciplina = await self.repository.adicionar(
            Disciplina(**dados.model_dump(), escola_id=tenant.escola_id, criado_por=tenant.usuario_id)
        )
        await self.repository.commit()
        return disciplina
```

### `controller.py`

```python
import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import require
from app.core.tenancy import Tenant
from app.database import get_db
from app.modules.disciplinas.repository import DisciplinaRepository
from app.modules.disciplinas.schemas import DisciplinaCriar, DisciplinaOut
from app.modules.disciplinas.service import DisciplinaService

router = APIRouter(prefix="/disciplinas", tags=["disciplinas"])


def get_service(db: AsyncSession = Depends(get_db)) -> DisciplinaService:
    return DisciplinaService(DisciplinaRepository(db))


@router.get("", response_model=list[DisciplinaOut])
async def listar(
    _tenant: Tenant = Depends(require("disciplina:ver")),
    service: DisciplinaService = Depends(get_service),
):
    return await service.listar()


@router.post("", response_model=DisciplinaOut, status_code=status.HTTP_201_CREATED)
async def criar(
    dados: DisciplinaCriar,
    tenant: Tenant = Depends(require("disciplina:criar")),
    service: DisciplinaService = Depends(get_service),
):
    return await service.criar(tenant, dados)
```

`require(...)` e `get_service` dependem do mesmo `get_db`; o FastAPI entrega a mesma sessão aos dois, por isso a escola definida pelo tenant vale nas queries do service. Declare o tenant **antes** do service nos parâmetros.

### `tasks.py` (opcional)

```python
from uuid import UUID

from app.database.session import definir_escola_ativa, get_sessionmaker


async def processar_material(ctx: dict, escola_id: str, material_id: str) -> None:
    async with get_sessionmaker()() as db:
        await definir_escola_ativa(db, UUID(escola_id))
        ...  # baixar do storage, extrair, chunks, embeddings, marcar como pronto
```

Registre em `app/worker.py` (`functions = [ping, processar_material]`) e enfileire no service com `await enfileirar("processar_material", str(escola_id), str(material.id))`.

### Registrar no `main.py`

```python
from app.modules.disciplinas.controller import router as disciplinas_router

app.include_router(disciplinas_router)
```

## Regras gerais

1. **Um módulo por domínio**, nome em português, no plural quando for uma coleção, igual ao nome da tabela principal (`escolas`, `disciplinas`, `materiais`). Exceções naturais: `auth`, `chat`, `superadmin`, `estatisticas`.
2. **Sempre os arquivos base** (`controller`, `service`, `repository`, `schemas`, `policies`, `models`). Se um módulo não tiver tabela própria (ex.: `estatisticas`, que lê a view), o `models.py` pode ficar sem classes, mas a separação de camadas se mantém.
3. **Entre módulos, um service chama o service do outro**, nunca o repository do outro. Usar o model de outro módulo em `ForeignKey`/`relationship` é permitido.
4. **Erros de negócio** são exceções de `app/core/exceptions.py`. O service não importa `HTTPException`; o handler converte em `{"code", "message"}`.
5. **Transação é do service**: o repository faz `flush`, o service chama `commit` quando a operação inteira deu certo.
6. **IA só por `core/ai`**, **arquivos só por `core/storage`**, **fila só por `core/redis.enfileirar`**, **e-mail só por `core/email.agendar_email`** (chamado depois do `commit`; o worker envia).
7. **Rate limit** nas rotas sensíveis com `@limiter.limit(...)` de `core/rate_limit.py`. Quando a chave depende do corpo (ex.: e-mail + IP no login), o service usa `tentativas_esgotadas` / `registrar_falha` / `limpar_falhas` do mesmo arquivo, com o limite vindo de `config/limits.py`.
8. **Nomes de domínio em português** (tabelas, colunas, módulos, classes como `Disciplina`); termos técnicos podem ficar em inglês (`controller`, `repository`, `get_db`). Comentários e mensagens ao usuário em português.
9. **Rotas sempre `async def`**, já que banco, Redis e IA são assíncronos.

## Módulos previstos

| Módulo | Responsabilidade | Fase |
|---|---|---|
| `auth` | Cadastro, login, refresh, logout, verificação de e-mail, recuperação de senha, troca de escola ativa | 2 |
| `escolas` | Escolas, membros e convites | 2 |
| `superadmin` | Criação de escolas e visão global (usa `get_admin_db`); reaproveita o `EscolaService` | 2 |
| `disciplinas` | Disciplinas, professores, código e senha de acesso, matrículas e configuração do tutor | 3 |
| `materiais` | URL de upload, registro, status e a tarefa `processar_material` (extração, chunks, embeddings) | 4 |
| `chat` | Conversas, mensagens, busca vetorial, prompt e SSE | 5 |
| `estatisticas` | Painéis do professor e do admin | 6 |

Os models das fases 3 a 6 já existem (migration `0004`): `disciplinas/models.py` (`Disciplina`, `DisciplinaProfessor`, `Matricula`, `Tutor`), `materiais/models.py` (`Material`, `Chunk`) e `chat/models.py` (`Conversa`, `Mensagem`).

### `disciplinas`

Rotas (todas com `require(...)`; a checagem fina fica nas policies do módulo):

| Rota | Permissão | Quem, na prática |
|---|---|---|
| `GET /disciplinas` | `disciplina:ver` | Admin: todas da escola. Professor: as suas. Aluno: as com matrícula ativa, com `tutor_liberado` (RN-10) e `arquivada` (RN-11) |
| `POST /disciplinas` | `disciplina:criar` | Admin. Gera o código de acesso, a senha (volta só nesta resposta) e o tutor padrão |
| `GET /disciplinas/{id}` | `disciplina:ver` | Detalhe com professores; contagens de alunos e materiais só para admin e professor |
| `PATCH /disciplinas/{id}` | `disciplina:editar` | Admin: nome, código acadêmico, período, descrição |
| `POST /disciplinas/{id}/arquivar` e `/desarquivar` | `disciplina:arquivar` | Admin |
| `POST /disciplinas/{id}/professores`, `DELETE .../professores/{usuario_id}` | `disciplina:atribuir_professor` | Admin; só professor ativo da escola |
| `GET` e `PATCH /disciplinas/{id}/acesso`, `POST .../acesso/senha` | `disciplina:acesso` | Admin e professor atribuído: código, entradas abertas, senha nova |
| `POST /disciplinas/entrar` | `disciplina:entrar` | Aluno logado entra com código e senha |
| `GET /disciplinas/{id}/alunos`, `POST .../alunos/{usuario_id}/remover` e `/readmitir` | `matricula:gerenciar` | Admin e professor atribuído |
| `GET /disciplinas/{id}/tutor` | `tutor:ver` | Admin e professor atribuído |
| `PUT /disciplinas/{id}/tutor` | `tutor:configurar` | Só o professor atribuído |

Quem ainda não tem conta, ou tem conta mas não é aluno da escola, entra pelas rotas públicas do `auth`: `POST /auth/disciplina/cadastrar` (cria a conta) e `POST /auth/disciplina/entrar` (confirma com a senha da conta). As tentativas erradas de código e senha contam em `TENTATIVAS_CODIGO_POR_MINUTO` por usuário (ou e-mail) e IP.

Os outros módulos usam o `DisciplinaService(db)`, nunca o repository, para obter a disciplina já com a regra de acesso aplicada:

| Método | Garante | Erro |
|---|---|---|
| `obter_para_ver(tenant, id)` | Admin, professor atribuído ou aluno com matrícula ativa | 403 `NAO_E_PROFESSOR_DA_DISCIPLINA` / `SEM_MATRICULA` |
| `obter_para_gerenciar(tenant, id)` | Admin ou professor atribuído | 403 `NAO_E_PROFESSOR_DA_DISCIPLINA` |
| `obter_para_professor(tenant, id)` | Só o professor atribuído | 403 `NAO_E_PROFESSOR_DA_DISCIPLINA` |
| `obter_para_aluno(tenant, id)` | Aluno com matrícula ativa (vale para arquivada: ler o histórico) | 403 `SEM_MATRICULA` |
| `obter_para_perguntar(tenant, id)` | Aluno com matrícula ativa, disciplina não arquivada e tutor liberado | 403 `SEM_MATRICULA`, 409 `DISCIPLINA_ARQUIVADA` / `TUTOR_NAO_LIBERADO` |
| `garantir_aberta(disciplina)` | Disciplina não arquivada (RN-11) | 409 `DISCIPLINA_ARQUIVADA` |
| `tutor_liberado(id)`, `garantir_tutor_liberado(id)` | Ao menos um material pronto (RN-10) | 409 `TUTOR_NAO_LIBERADO` |
| `obter_tutor(id)` | Configuração do tutor (sem checar permissão) | |
| `ids_professores(id)`, `ids_visiveis(tenant)`, `listar_arquivadas_antes(corte)` | Apoio a painéis e retenção | |

Disciplina de outra escola dá 404 `DISCIPLINA_NAO_ENCONTRADA` em todos (o RLS esconde). O `MaterialService` expõe `disciplina_tem_material_pronto(id)`, `contar_prontos(id)` e `contar_prontos_por_disciplina(ids)`; o `disciplinas` o importa dentro do método, porque `materiais` importa o `DisciplinaService` no topo.

### `materiais`

Rotas sob `/disciplinas/{id}/materiais` (enviar e remover: só o professor atribuído; ver: admin e professor atribuído; disciplina arquivada não recebe nem perde material):

| Rota | Permissão | O que faz |
|---|---|---|
| `POST .../upload-url` | `material:criar` | Passo 1: valida formato (`TIPOS_ACEITOS`), tamanho (`MAX_UPLOAD_MB`), vaga (`MAX_ARQUIVOS_POR_DISCIPLINA`) e arquivo repetido (`sha256`; 409 `MATERIAL_DUPLICADO` com `dados.material_id` e `dados.titulo`, a menos que venha `substituir_id`). Devolve `material_id`, a URL pré-assinada, os headers do `PUT` e `expira_em` (`VALIDADE_URL_UPLOAD_MINUTOS`) |
| `POST ...` | `material:criar` | Passo 2: recalcula a chave (`chave_material`; nunca vem do cliente), confere no storage que o arquivo chegou e o tamanho real, cria o material `pendente` e enfileira `processar_material`. Com `substituir_id`, o antigo sai (trechos e arquivo) |
| `GET ...`, `GET .../{material_id}` | `material:ver` | Lista e status (polling) |
| `GET .../{material_id}/download-url` | `material:ver` | URL pré-assinada de leitura |
| `PATCH .../{material_id}` | `material:criar` | Liga e desliga destinos e corrige título e tipo (UC-25). Entrar no tutor volta a `pendente` e enfileira; sair apaga os trechos na hora (RN-18). Sem destino: 400 `SEM_DESTINO` (RN-21) |
| `DELETE .../{material_id}` | `material:remover` | Apaga o material, os trechos (cascata) e o arquivo (RN-12) |
| `GET .../publicados`, `GET .../publicados/{material_id}`, `GET .../publicados/{material_id}/download-url` | `material:ver_publicados` (aluno, matrícula ativa) | Só o que está publicado (RN-19): `MaterialPublicadoOut` com `secoes` e `tutor_conhece`, sem status nem erro. Declaradas antes de `/{material_id}` |

**Acervo (UC-25 a UC-27, migration `0005`):** cada material tem os destinos `no_tutor`, `em_listas`, `em_acompanhamento`, `em_provas_antigas` e `prova_visivel_aluno` (check: ao menos um dos quatro primeiros; a prova só fica visível dentro de provas antigas). No envio eles vêm no passo 2 (padrão: só o tutor); ao substituir, o novo herda os do antigo. `status` é o processamento para o tutor: arquivo fora dele nasce `pronto`, sem trechos, e não entra na fila. Só material com `no_tutor` conta para liberar o tutor (RN-10) e entra na busca (RN-18). As regras puras ficam em `policies.py` (`normalizar_destinos`, `secoes_do_aluno`).

`tasks.processar_material(ctx, escola_id, material_id)` (registrada no `worker.py` com `max_tries = MAX_TENTATIVAS_PROCESSAMENTO + 1`): marca `processando`, baixa, grava o `sha256` real, extrai markdown por página com `pymupdf4llm` (sem OCR), divide em trechos (`TAMANHO_TRECHO_TOKENS`, `SOBREPOSICAO_TRECHO_TOKENS`, 1 token ≈ 4 caracteres, um trecho nunca passa de uma página para outra, bloco de código só é partido se sozinho não couber), gera os embeddings e grava tudo com `pronto` numa transação com a linha do material travada. Material que saiu do tutor no meio: nada é gravado e o arquivo fica (ele continua nas outras abas). Arquivo inválido, protegido, sem texto ou com páginas demais vira `erro` na hora; falha de download, extração ou embeddings volta para a fila (`arq.Retry`, espera `ESPERA_REPROCESSAMENTO_SEGUNDOS` x tentativa) e na última vira `erro`, sem trechos. Material removido no meio: a tarefa para e apaga o arquivo. O log `material_pronto` traz `segundos_pendente_ate_pronto` (RNF-07).

Para o chat: `MaterialService.ids_existentes(ids)` devolve os materiais citados em respostas antigas que ainda existem; os outros aparecem como "material removido" (RN-12). `obter_publicado(disciplina_id, material_id)` confere o arquivo aberto ao lado do chat (UC-27).

### `chat`

Rotas do aluno (`chat:usar` + matrícula ativa) e da área de teste do professor (`tutor:testar` + professor atribuído; conversas com `teste = true`, que funcionam antes de o tutor ser liberado e ficam fora do limite diário e do painel):

| Rota | Faz |
|---|---|
| `GET` e `POST /disciplinas/{id}/conversas` | Lista as conversas do próprio aluno (mais recentes primeiro) e cria uma. `POST` aceita `{material_id}` de um arquivo publicado (UC-27; senão 404 `MATERIAL_NAO_ENCONTRADO`) e `GET ?material_id=` lista só as conversas daquele arquivo |
| `GET .../conversas/{conversa_id}/mensagens` | Histórico com fontes; fonte de material removido vem com `removido: true` (RN-12) |
| `POST .../conversas/{conversa_id}/mensagens` `{conteudo}` | Pergunta; resposta em SSE |
| `POST .../mensagens/{mensagem_id}/tentar-novamente` | Gera de novo a resposta da última pergunta que ficou sem resposta; SSE; não conta no limite |
| `POST .../mensagens/{mensagem_id}/avaliacao` `{valor: 1 \| -1}` | Avalia a resposta do tutor (pode trocar o voto) |
| As mesmas sob `/disciplinas/{id}/teste/conversas...` | Área de teste do professor (sem avaliação) |

Eventos SSE: `inicio` (`mensagem_id` da pergunta, `conversa_id`, `restantes`), `token` (`texto`), `fontes` (`fontes`), `fim` (`mensagem_id` da resposta, `tokens_entrada`, `tokens_saida`, `latencia_ms`, `sem_fonte`) e `erro` (`code`, `message`, `mensagem_id`, `pode_tentar_novamente`). Recusas antes do stream (matrícula, arquivada, tutor não liberado, `LIMITE_DIARIO` com `volta_em`) voltam como JSON comum.

O `service.py` faz as checagens e salva a pergunta na sessão da requisição; o gerador do stream abre **sessões próprias** (`get_sessionmaker()` + `definir_escola_ativa`) para gravar a classificação e a resposta, e não segura conexão enquanto o LLM escreve. A busca vetorial fica no `repository.py` do chat e filtra por `escola_id` e `disciplina_id`, além do RLS (RN-04), e só por material com `no_tutor` (RN-18). O tipo de cada trecho é o efetivo para a RN-06: arquivo em provas antigas vale como prova e em listas, como lista (RN-20). Numa conversa com arquivo aberto (`conversas.material_id`, UC-27) o prompt diz qual arquivo o aluno vê e a busca junta aos trechos gerais até `TRECHOS_ARQUIVO_ABERTO_POR_RESPOSTA` trechos daquele arquivo, com corte `SIMILARIDADE_MINIMA_ARQUIVO_ABERTO` (`juntar_trechos`). O prompt é montado por funções puras no `service.py` (`montar_prompt`, `fontes_usadas`, `interpretar_classificacao`). Os tokens das chamadas auxiliares (classificação/reescrita e rótulo de assunto) são somados aos da resposta do tutor.

### `estatisticas`, retenção e exclusão de conta (fase 6)

| Rota | Permissão | O que faz |
|---|---|---|
| `GET /disciplinas/{id}/painel?dias=7\|30` | `estatisticas:disciplina` + `obter_para_gerenciar` | Painel da disciplina (UC-16, RF-38, RF-39): alunos ativos, perguntas, respostas sem fonte, avaliações, perguntas por dia (todos os dias do período, no fuso de `FUSO_LIMITE_DIARIO`), assuntos mais perguntados, perguntas sem fonte e respostas avaliadas negativamente. `dias` só em `PERIODOS_PAINEL_DIAS`; listas até `MAX_ITENS_PAINEL` |
| `GET /superadmin/uso?dias=7\|30` | `require_superadmin` (`get_admin_db`) | Tokens de entrada e saída, alunos ativos e tokens por aluno ativo de cada escola (RNF-11) |
| `POST /auth/conta/excluir` `{senha}` | usuário logado (`get_claims`) | Exclusão da própria conta (RNF-05) |

- O módulo `estatisticas` não tem tabela: o repository lê `conversas` e `mensagens` com consultas agregadas, sempre sem as conversas de teste (UC-15). "Pergunta" é mensagem do aluno com `pergunta_nova is not false` (RN-15). O `superadmin` chama o `EstatisticaService` com a sessão sem RLS.
- **RN-08:** a resposta do painel não tem nome, e-mail nem id de aluno, conversa ou mensagem; só textos, datas e contagens.
- **Retenção (RN-17):** `app/modules/chat/tasks.py::apagar_conversas_vencidas`, registrada em `cron_jobs` do `app/worker.py` (todo dia às 3h no fuso de `FUSO_LIMITE_DIARIO`). Apaga, em todas as escolas (sessão sem RLS), as conversas das disciplinas arquivadas há mais de `RETENCAO_CONVERSAS_DIAS` e registra no log quantas por escola.
- **Exclusão de conta (RNF-05):** confere a senha (no mesmo limite do login), recusa superadmin e o único admin ativo de uma escola (`ULTIMO_ADMIN`), apaga conversas, matrículas, atribuições de professor, vínculos, sessões, tokens de e-mail e convites para o e-mail, e anonimiza a linha de `usuarios` (disciplinas, convites e materiais criados pela pessoa apontam para ela). O e-mail de confirmação vai para o endereço original.

## Rodando e testando

- **Tudo no Docker:** `docker compose -f infra/docker-compose.yml up -d --build` (detalhes em [multi-escola.md](multi-escola.md#ambiente-local-completo)).
- **API fora do Docker** (com Postgres, Redis e storage no Docker): `npm run dev:back` na raiz, com o `backend/.env` copiado do `.env.example`.
- **Testes:** `pip install -r requirements-dev.txt` e `pytest` dentro de `backend/`, com o Postgres do compose rodando. Sem banco, os testes de isolamento são pulados.
- **Windows:** o psycopg assíncrono não funciona com o event loop padrão do Windows (Proactor). O uvicorn com `--reload` (usado no `npm run dev:back`) já usa o loop compatível; em scripts, use `asyncio.run(..., loop_factory=asyncio.SelectorEventLoop)`.
