"""Um convite em aberto por e-mail em cada escola (UC-08, RF-11, RF-12).

Convidar de novo um e-mail com convite vencido renova o mesmo convite, em vez
de criar outro. O índice impede que dois envios ao mesmo tempo criem dois
convites em aberto para o mesmo e-mail.

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-12
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        "create unique index convites_em_aberto_por_email on convites (escola_id, email)"
        " where aceito_em is null"
    )


def downgrade() -> None:
    op.execute("drop index convites_em_aberto_por_email")
