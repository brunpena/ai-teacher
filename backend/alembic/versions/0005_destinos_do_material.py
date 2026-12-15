"""Acervo da disciplina: cada material diz onde aparece (UC-25, UC-26, UC-27, RN-18 a RN-21).

- materiais: destinos do arquivo. Um arquivo é enviado uma vez e o professor liga
  ou desliga cada destino depois, sem enviar de novo:
    - no_tutor: vira trechos com embedding e entra nas respostas (o que já existia;
      materiais antigos continuam no tutor);
    - em_listas: aba "Listas de exercícios" (o aluno vê);
    - em_acompanhamento: aba "Materiais de acompanhamento" (o aluno vê);
    - em_provas_antigas: acervo "Provas antigas" (só o professor, a não ser que
      prova_visivel_aluno esteja ligado).
  Todo material tem ao menos um destino (check). prova_visivel_aluno só vale com
  em_provas_antigas.
- conversas: material_id do arquivo que o aluno está vendo quando conversa com o
  tutor ao lado dele (UC-27). Material removido: a conversa fica, sem o vínculo.

Nenhuma tabela nova: o RLS de materiais e conversas continua valendo.

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-15
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0005"
down_revision: str | None = "0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _executar(*comandos: str) -> None:
    for comando in comandos:
        op.execute(comando)


def upgrade() -> None:
    _executar(
        "alter table materiais add column no_tutor boolean not null default true",
        "alter table materiais add column em_listas boolean not null default false",
        "alter table materiais add column em_acompanhamento boolean not null default false",
        "alter table materiais add column em_provas_antigas boolean not null default false",
        "alter table materiais add column prova_visivel_aluno boolean not null default false",
        "alter table materiais add constraint materiais_algum_destino"
        " check (no_tutor or em_listas or em_acompanhamento or em_provas_antigas)",
        "alter table materiais add constraint materiais_prova_visivel_so_em_provas"
        " check (em_provas_antigas or not prova_visivel_aluno)",
        "create index materiais_disciplina_publicados on materiais (disciplina_id)"
        " where em_listas or em_acompanhamento or prova_visivel_aluno",
        "alter table conversas add column material_id uuid references materiais(id) on delete set null",
        "create index conversas_material on conversas (material_id) where material_id is not null",
    )


def downgrade() -> None:
    _executar(
        "drop index conversas_material",
        "alter table conversas drop column material_id",
        "drop index materiais_disciplina_publicados",
        "alter table materiais drop constraint materiais_prova_visivel_so_em_provas",
        "alter table materiais drop constraint materiais_algum_destino",
        "alter table materiais drop column prova_visivel_aluno",
        "alter table materiais drop column em_provas_antigas",
        "alter table materiais drop column em_acompanhamento",
        "alter table materiais drop column em_listas",
        "alter table materiais drop column no_tutor",
    )
