"""Schema inicial multi-escola: 14 tabelas, RLS por escola e view de estatísticas.

Modelagem descrita em docs/arquitetura/multi-escola.md. A dimensão
vector(1024) corresponde ao bge-m3; com text-embedding-3-small use 1536.

Revision ID: 0001
Revises:
Create Date: 2026-12-06
"""

import os
from collections.abc import Sequence

from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

EMBEDDING_DIM = 1024
API_ROLE = "ai_teacher_api"

# Tabelas com dados de escola: todas têm escola_id e ficam sob RLS
TABELAS_POR_ESCOLA = [
    "escola_membros",
    "convites",
    "disciplinas",
    "disciplina_professores",
    "matriculas",
    "tutores",
    "materiais",
    "chunks",
    "conversas",
    "mensagens",
]

# Depois de um SET LOCAL, a conexão do pool volta com '' (não NULL) na variável;
# o nullif evita o erro de converter '' para uuid.
ESCOLA_ATIVA = "nullif(current_setting('app.escola_id', true), '')::uuid"
USUARIO_ATIVO = "nullif(current_setting('app.usuario_id', true), '')::uuid"


def _executar(*comandos: str) -> None:
    # Um comando por execute: o psycopg não aceita vários comandos numa só chamada com parâmetros
    for comando in comandos:
        op.execute(comando)


def upgrade() -> None:
    # ===================== Extensões e tipos =====================
    _executar(
        "create extension if not exists vector",
        "create extension if not exists citext",
        "create type papel_escola as enum ('admin', 'professor', 'aluno')",
        "create type tipo_token_email as enum ('verificacao', 'recuperacao')",
        "create type tipo_material as enum ('slide', 'apostila', 'lista', 'prova', 'codigo', 'outro')",
        "create type status_material as enum ('pendente', 'processando', 'pronto', 'erro')",
        "create type nivel_ajuda as enum ('dica', 'guiado', 'completo')",
        "create type autor_mensagem as enum ('aluno', 'tutor')",
    )

    # ===================== Globais (sem RLS) =====================
    _executar(
        """
        create table usuarios (
          id                  uuid primary key default gen_random_uuid(),
          email               citext not null unique,
          nome                text not null,
          senha_hash          text not null,
          email_verificado_em timestamptz,
          is_superadmin       boolean not null default false,
          ativo               boolean not null default true,
          criado_em           timestamptz not null default now(),
          atualizado_em       timestamptz not null default now()
        )
        """,
        """
        create table escolas (
          id                    uuid primary key default gen_random_uuid(),
          nome                  text not null,
          slug                  text not null unique check (slug ~ '^[a-z0-9-]{2,40}$'),
          ativa                 boolean not null default true,
          plano                 text not null default 'piloto',
          limite_msgs_aluno_dia int not null default 50,
          criado_em             timestamptz not null default now()
        )
        """,
        """
        create table sessoes (
          id          uuid primary key default gen_random_uuid(),
          usuario_id  uuid not null references usuarios(id) on delete cascade,
          escola_id   uuid references escolas(id) on delete cascade,
          token_hash  text not null unique,
          expira_em   timestamptz not null,
          revogada_em timestamptz,
          user_agent  text,
          ip          inet,
          criado_em   timestamptz not null default now()
        )
        """,
        "create index on sessoes (usuario_id)",
        """
        create table tokens_email (
          id         uuid primary key default gen_random_uuid(),
          usuario_id uuid not null references usuarios(id) on delete cascade,
          tipo       tipo_token_email not null,
          token_hash text not null unique,
          expira_em  timestamptz not null,
          usado_em   timestamptz,
          criado_em  timestamptz not null default now()
        )
        """,
    )

    # ===================== Por escola (RLS) =====================
    _executar(
        """
        create table escola_membros (
          escola_id  uuid not null references escolas(id) on delete cascade,
          usuario_id uuid not null references usuarios(id) on delete cascade,
          papel      papel_escola not null,
          ativo      boolean not null default true,
          criado_em  timestamptz not null default now(),
          primary key (escola_id, usuario_id)
        )
        """,
        "create index on escola_membros (usuario_id)",
        """
        create table convites (
          id          uuid primary key default gen_random_uuid(),
          escola_id   uuid not null references escolas(id) on delete cascade,
          email       citext not null,
          papel       papel_escola not null,
          token_hash  text not null unique,
          criado_por  uuid not null references usuarios(id),
          expira_em   timestamptz not null,
          aceito_em   timestamptz,
          criado_em   timestamptz not null default now()
        )
        """,
        """
        create table disciplinas (
          id         uuid primary key default gen_random_uuid(),
          escola_id  uuid not null references escolas(id) on delete cascade,
          nome       text not null,
          codigo     text,
          periodo    text,
          descricao  text,
          arquivada  boolean not null default false,
          criado_por uuid not null references usuarios(id),
          criado_em  timestamptz not null default now(),
          unique (escola_id, codigo, periodo)
        )
        """,
        "create index on disciplinas (escola_id)",
        """
        create table disciplina_professores (
          disciplina_id uuid not null references disciplinas(id) on delete cascade,
          usuario_id    uuid not null references usuarios(id) on delete cascade,
          escola_id     uuid not null references escolas(id) on delete cascade,
          primary key (disciplina_id, usuario_id)
        )
        """,
        """
        create table matriculas (
          disciplina_id uuid not null references disciplinas(id) on delete cascade,
          usuario_id    uuid not null references usuarios(id) on delete cascade,
          escola_id     uuid not null references escolas(id) on delete cascade,
          criado_em     timestamptz not null default now(),
          primary key (disciplina_id, usuario_id)
        )
        """,
        "create index on matriculas (usuario_id)",
        """
        create table tutores (
          disciplina_id        uuid primary key references disciplinas(id) on delete cascade,
          escola_id            uuid not null references escolas(id) on delete cascade,
          nome                 text not null,
          instrucoes           text not null default '',
          nivel_ajuda          nivel_ajuda not null default 'guiado',
          nao_resolver_provas  boolean not null default true,
          modelo               text,
          temperatura          numeric(3,2) not null default 0.3,
          atualizado_em        timestamptz not null default now()
        )
        """,
        """
        create table materiais (
          id            uuid primary key default gen_random_uuid(),
          escola_id     uuid not null references escolas(id) on delete cascade,
          disciplina_id uuid not null references disciplinas(id) on delete cascade,
          enviado_por   uuid not null references usuarios(id),
          titulo        text not null,
          tipo          tipo_material not null,
          storage_key   text not null unique,
          mime          text not null,
          tamanho_bytes bigint not null,
          paginas       int,
          status        status_material not null default 'pendente',
          erro          text,
          criado_em     timestamptz not null default now(),
          processado_em timestamptz
        )
        """,
        "create index on materiais (disciplina_id)",
        f"""
        create table chunks (
          id            bigint generated always as identity primary key,
          escola_id     uuid not null references escolas(id) on delete cascade,
          disciplina_id uuid not null references disciplinas(id) on delete cascade,
          material_id   uuid not null references materiais(id) on delete cascade,
          ordem         int not null,
          pagina        int,
          conteudo      text not null,
          tokens        int not null,
          embedding     vector({EMBEDDING_DIM}) not null,
          tsv           tsvector generated always as (to_tsvector('portuguese', conteudo)) stored,
          criado_em     timestamptz not null default now(),
          unique (material_id, ordem)
        )
        """,
        "create index on chunks (disciplina_id)",
        "create index on chunks using hnsw (embedding vector_cosine_ops)",
        "create index on chunks using gin (tsv)",
        """
        create table conversas (
          id            uuid primary key default gen_random_uuid(),
          escola_id     uuid not null references escolas(id) on delete cascade,
          disciplina_id uuid not null references disciplinas(id) on delete cascade,
          aluno_id      uuid not null references usuarios(id) on delete cascade,
          titulo        text,
          criado_em     timestamptz not null default now(),
          atualizado_em timestamptz not null default now()
        )
        """,
        "create index on conversas (aluno_id, disciplina_id)",
        """
        create table mensagens (
          id             bigint generated always as identity primary key,
          escola_id      uuid not null references escolas(id) on delete cascade,
          conversa_id    uuid not null references conversas(id) on delete cascade,
          autor          autor_mensagem not null,
          conteudo       text not null,
          fontes         jsonb not null default '[]',
          modelo         text,
          tokens_entrada int,
          tokens_saida   int,
          latencia_ms    int,
          avaliacao      smallint check (avaliacao in (-1, 1)),
          criado_em      timestamptz not null default now()
        )
        """,
        "create index on mensagens (conversa_id, criado_em)",
        "comment on column mensagens.fontes is 'Lista de {chunk_id, material_id, titulo, pagina}'",
    )

    # ===================== Usuário da API (sujeito ao RLS) =====================
    senha = os.environ.get("API_DB_PASSWORD", "troque-esta-senha").replace("'", "''")
    _executar(
        f"""
        do $$
        begin
          if not exists (select from pg_roles where rolname = '{API_ROLE}') then
            create role {API_ROLE} login password '{senha}';
          end if;
        end $$
        """,
        f"grant usage on schema public to {API_ROLE}",
        f"grant select, insert, update, delete on all tables in schema public to {API_ROLE}",
        f"grant usage, select on all sequences in schema public to {API_ROLE}",
        # A tabela de controle do Alembic não é da conta da API
        f"revoke all on alembic_version from {API_ROLE}",
        # Tabelas criadas por migrations futuras já nascem com as mesmas permissões
        f"alter default privileges in schema public grant select, insert, update, delete on tables to {API_ROLE}",
        f"alter default privileges in schema public grant usage, select on sequences to {API_ROLE}",
    )

    # ===================== RLS =====================
    for tabela in TABELAS_POR_ESCOLA:
        _executar(
            f"alter table {tabela} enable row level security",
            f"""
            create policy tenant_isolation on {tabela}
              using (escola_id = {ESCOLA_ATIVA})
              with check (escola_id = {ESCOLA_ATIVA})
            """,
        )
    # Sem escola ativa (login, trocar de escola), o usuário enxerga os próprios vínculos
    _executar(
        f"""
        create policy membro_proprio on escola_membros for select
          using (usuario_id = {USUARIO_ATIVO})
        """
    )

    # ===================== Estatísticas =====================
    _executar(
        """
        create view estatisticas_disciplina with (security_invoker = true) as
        select
          c.escola_id,
          c.disciplina_id,
          count(distinct c.aluno_id)                                       as alunos_ativos,
          count(*) filter (where m.autor = 'aluno')                        as perguntas,
          count(*) filter (where m.autor = 'tutor' and m.fontes = '[]')    as respostas_sem_fonte,
          count(*) filter (where m.avaliacao = -1)                         as avaliacoes_negativas,
          sum(coalesce(m.tokens_entrada, 0) + coalesce(m.tokens_saida, 0)) as tokens
        from conversas c
        join mensagens m on m.conversa_id = c.id
        where m.criado_em > now() - interval '30 days'
        group by c.escola_id, c.disciplina_id
        """,
        f"grant select on estatisticas_disciplina to {API_ROLE}",
    )


def downgrade() -> None:
    _executar(
        "drop view if exists estatisticas_disciplina",
        "drop table if exists mensagens, conversas, chunks, materiais, tutores, matriculas,"
        " disciplina_professores, disciplinas, convites, escola_membros, tokens_email,"
        " sessoes, escolas, usuarios cascade",
        "drop type if exists autor_mensagem, nivel_ajuda, status_material, tipo_material,"
        " tipo_token_email, papel_escola",
        f"""
        do $$
        begin
          if exists (select from pg_roles where rolname = '{API_ROLE}') then
            alter default privileges in schema public revoke all on tables from {API_ROLE};
            alter default privileges in schema public revoke all on sequences from {API_ROLE};
            revoke all on all tables in schema public from {API_ROLE};
            revoke all on all sequences in schema public from {API_ROLE};
            revoke all on schema public from {API_ROLE};
            drop role {API_ROLE};
          end if;
        end $$
        """,
    )
