import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.materiais.models import Material


class MaterialRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def contar_prontos(self, disciplina_ids: list[uuid.UUID]) -> dict[uuid.UUID, int]:
        """Materiais com status "pronto" por disciplina. Disciplina sem nenhum não aparece."""
        if not disciplina_ids:
            return {}
        linhas = await self.db.execute(
            select(Material.disciplina_id, func.count())
            .where(Material.disciplina_id.in_(disciplina_ids), Material.status == "pronto")
            .group_by(Material.disciplina_id)
        )
        return {disciplina_id: total for disciplina_id, total in linhas}
