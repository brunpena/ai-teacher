import uuid
from datetime import datetime

from sqlalchemy import Row, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.escolas.models import Convite, Escola, EscolaMembro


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

    async def obter_convite_por_hash(self, token_hash: str) -> Convite | None:
        # Sob RLS: só acha convites da escola ativa. `for update`: dois aceites ao mesmo tempo não passam
        return await self.db.scalar(
            select(Convite).where(Convite.token_hash == token_hash).with_for_update()
        )

    async def listar_com_resumo(self, agora: datetime) -> list[Row]:
        """Todas as escolas, com admins ativos e convites de admin pendentes.

        Atravessa escolas: só funciona na sessão do superadmin (`get_admin_db`).
        Com o RLS, as contagens viriam zeradas.
        """
        admins = (
            select(func.count())
            .where(
                EscolaMembro.escola_id == Escola.id,
                EscolaMembro.papel == "admin",
                EscolaMembro.ativo.is_(True),
            )
            .scalar_subquery()
        )
        convites = (
            select(func.count())
            .where(
                Convite.escola_id == Escola.id,
                Convite.papel == "admin",
                Convite.aceito_em.is_(None),
                Convite.expira_em > agora,
            )
            .scalar_subquery()
        )
        resultado = await self.db.execute(
            select(Escola, admins.label("admins"), convites.label("convites_admin_pendentes")).order_by(
                Escola.nome
            )
        )
        return list(resultado)

    async def adicionar(self, objeto: Escola | Convite | EscolaMembro) -> None:
        self.db.add(objeto)
        await self.db.flush()
        await self.db.refresh(objeto)

    async def commit(self) -> None:
        await self.db.commit()

    async def rollback(self) -> None:
        await self.db.rollback()
