"""Registra quando o usuário aceitou o termo de uso (RNF-04, UC-01).

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-12
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("alter table usuarios add column termos_aceitos_em timestamptz")


def downgrade() -> None:
    op.execute("alter table usuarios drop column termos_aceitos_em")
