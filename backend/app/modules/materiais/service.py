"""Materiais da disciplina (UC-13, UC-14, UC-22).

Por enquanto só o que o módulo `disciplinas` precisa para liberar o tutor (RN-10, RF-25).
"""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.materiais.repository import MaterialRepository


class MaterialService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = MaterialRepository(db)

    async def contar_prontos(self, disciplina_id: uuid.UUID) -> int:
        return (await self.repository.contar_prontos([disciplina_id])).get(disciplina_id, 0)

    async def contar_prontos_por_disciplina(self, disciplina_ids: list[uuid.UUID]) -> dict[uuid.UUID, int]:
        """Materiais prontos de cada disciplina (zero para quem não tem nenhum)."""
        contagem = await self.repository.contar_prontos(disciplina_ids)
        return {disciplina_id: contagem.get(disciplina_id, 0) for disciplina_id in disciplina_ids}

    async def disciplina_tem_material_pronto(self, disciplina_id: uuid.UUID) -> bool:
        """RN-10: o tutor só fica visível aos alunos com ao menos um material pronto."""
        return await self.contar_prontos(disciplina_id) > 0
