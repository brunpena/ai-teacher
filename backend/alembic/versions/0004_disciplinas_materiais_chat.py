"""Colunas das fases 3 a 6: acesso à disciplina, matrícula ativa, material repetido e painel.

- disciplinas: código de acesso único na escola, hash da senha, entradas abertas
  e data do arquivamento (RF-15, RF-45, RN-16, RN-17). O `codigo` continua sendo
  o código acadêmico opcional da RF-13; o aluno digita o `codigo_acesso`.
- matriculas: ativa e removida_em (RF-45, RN-02): remover não apaga o histórico.
- materiais: sha256 do arquivo, para avisar quando o mesmo arquivo é enviado de novo (UC-13).
- conversas: teste (UC-15): conversa do professor na área de teste, fora do painel e do limite diário.
- mensagens: pergunta_nova, pergunta_reescrita e assunto (RF-38, RF-42, RF-43, RN-15).
- view estatisticas_disciplina: ignora conversas de teste e conta como pergunta só
  mensagem do aluno que não é continuação (RN-15).

Nenhuma tabela nova: o RLS das tabelas existentes continua valendo.

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-14
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0004"
down_revision: str | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

API_ROLE = "ai_teacher_api"

VIEW_ANTIGA = """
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
"""

# RN-15: continuação (pergunta_nova = false) não conta como pergunta. Mensagem antiga,
# sem classificação (null), conta. Conversa de teste do professor (UC-15) fica de fora.
VIEW_NOVA = """
create view estatisticas_disciplina with (security_invoker = true) as
select
  c.escola_id,
  c.disciplina_id,
  count(distinct c.aluno_id)                                                      as alunos_ativos,
  count(*) filter (where m.autor = 'aluno' and m.pergunta_nova is not false)      as perguntas,
  count(*) filter (where m.autor = 'tutor' and m.fontes = '[]')                   as respostas_sem_fonte,
  count(*) filter (where m.avaliacao = -1)                                        as avaliacoes_negativas,
  sum(coalesce(m.tokens_entrada, 0) + coalesce(m.tokens_saida, 0))                as tokens
from conversas c
join mensagens m on m.conversa_id = c.id
where m.criado_em > now() - interval '30 days'
  and not c.teste
group by c.escola_id, c.disciplina_id
"""


def _executar(*comandos: str) -> None:
    for comando in comandos:
        op.execute(comando)


def upgrade() -> None:
    # ---------- disciplinas (RF-15, RF-45, RN-16, RN-17) ----------
    _executar(
        "alter table disciplinas add column codigo_acesso citext",
        "alter table disciplinas add column senha_acesso_hash text",
        "alter table disciplinas add column entradas_abertas boolean not null default true",
        "alter table disciplinas add column arquivada_em timestamptz",
        # Disciplinas que já existiam ganham um código derivado do id (único na prática).
        # Sem senha definida ninguém entra: o professor gera a senha pela API.
        "update disciplinas set codigo_acesso = 'D-' || upper(substr(replace(id::text, '-', ''), 1, 10))"
        " where codigo_acesso is null",
        "update disciplinas set arquivada_em = now() where arquivada and arquivada_em is null",
        "alter table disciplinas alter column codigo_acesso set not null",
        "alter table disciplinas add constraint disciplinas_codigo_acesso_unico"
        " unique (escola_id, codigo_acesso)",
        # Todo tutor nasce com a disciplina (UC-09); as que já existiam ganham o padrão
        "insert into tutores (disciplina_id, escola_id, nome)"
        " select d.id, d.escola_id, 'Tutor de ' || d.nome from disciplinas d"
        " where not exists (select 1 from tutores t where t.disciplina_id = d.id)",
    )

    # ---------- matriculas (RF-45, RN-02) ----------
    _executar(
        "alter table matriculas add column ativa boolean not null default true",
        "alter table matriculas add column removida_em timestamptz",
        "create index matriculas_disciplina_ativa on matriculas (disciplina_id) where ativa",
    )

    # ---------- materiais (UC-13: mesmo arquivo enviado de novo) ----------
    _executar(
        "alter table materiais add column sha256 text",
        "create index materiais_disciplina_sha256 on materiais (disciplina_id, sha256)",
    )

    # ---------- conversas (UC-15) ----------
    _executar("alter table conversas add column teste boolean not null default false")

    # ---------- mensagens (RF-38, RF-42, RF-43, RN-15) ----------
    _executar(
        "alter table mensagens add column pergunta_nova boolean",
        "alter table mensagens add column pergunta_reescrita text",
        "alter table mensagens add column assunto text",
        "create index mensagens_escola_criado_em on mensagens (escola_id, criado_em)",
        "comment on column mensagens.pergunta_nova is"
        " 'Só em mensagens do aluno: true = assunto novo, false = continuação (RN-15)'",
    )

    # ---------- view do painel (RN-15) ----------
    _executar(
        "drop view estatisticas_disciplina",
        VIEW_NOVA,
        f"grant select on estatisticas_disciplina to {API_ROLE}",
    )


def downgrade() -> None:
    _executar(
        "drop view estatisticas_disciplina",
        VIEW_ANTIGA,
        f"grant select on estatisticas_disciplina to {API_ROLE}",
        "drop index mensagens_escola_criado_em",
        "alter table mensagens drop column assunto",
        "alter table mensagens drop column pergunta_reescrita",
        "alter table mensagens drop column pergunta_nova",
        "alter table conversas drop column teste",
        "drop index materiais_disciplina_sha256",
        "alter table materiais drop column sha256",
        "drop index matriculas_disciplina_ativa",
        "alter table matriculas drop column removida_em",
        "alter table matriculas drop column ativa",
        "alter table disciplinas drop constraint disciplinas_codigo_acesso_unico",
        "alter table disciplinas drop column arquivada_em",
        "alter table disciplinas drop column entradas_abertas",
        "alter table disciplinas drop column senha_acesso_hash",
        "alter table disciplinas drop column codigo_acesso",
    )
