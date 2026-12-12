import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.escolas.models import Escola, EscolaMembro


class EscolaRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def obter_por_slug(self, slug: str) -> Escola | None:
        return await self.db.scalar(select(Escola).where(Escola.slug == slug.lower()))

    async def obter(self, escola_id: uuid.UUID) -> Escola | None:
        return await self.db.get(Escola, escola_id)

    async def obter_vinculo(self, escola_id: uuid.UUID, usuario_id: uuid.UUID) -> EscolaMembro | None:
        # Sob RLS: só retorna algo se a escola ativa da sessão for `escola_id`
        return await self.db.scalar(
            select(EscolaMembro).where(
                EscolaMembro.escola_id == escola_id, EscolaMembro.usuario_id == usuario_id
            )
        )
