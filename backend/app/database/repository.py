from sqlalchemy.ext.asyncio import AsyncSession


class RepositorioBase:
    """Base dos repositories: guarda a sessão e expõe o fim da transação ao service."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def commit(self) -> None:
        await self.db.commit()

    async def rollback(self) -> None:
        await self.db.rollback()
