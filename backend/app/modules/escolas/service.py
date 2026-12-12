import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.database import definir_escola_ativa
from app.modules.escolas.models import Escola
from app.modules.escolas.policies import vinculo_permite_entrar
from app.modules.escolas.repository import EscolaRepository


class EscolaService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = EscolaRepository(db)

    async def obter_por_slug(self, slug: str) -> Escola | None:
        return await self.repository.obter_por_slug(slug)

    async def obter(self, escola_id: uuid.UUID) -> Escola | None:
        return await self.repository.obter(escola_id)

    async def papel_ativo(self, escola: Escola, usuario_id: uuid.UUID) -> str | None:
        """Papel do usuário na escola, ou None se ele não for membro ativo.

        Usado no login e no refresh, antes de existir um tenant: prende a sessão
        à escola (RLS) para conseguir ler o vínculo em `escola_membros`.
        """
        await definir_escola_ativa(self.db, escola.id, usuario_id)
        vinculo = await self.repository.obter_vinculo(escola.id, usuario_id)
        return vinculo.papel if vinculo_permite_entrar(vinculo) else None
