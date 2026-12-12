import uuid
from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.auth.models import Sessao, Usuario


class AuthRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # ---------- Usuários ----------

    async def obter_usuario(self, usuario_id: uuid.UUID) -> Usuario | None:
        return await self.db.get(Usuario, usuario_id)

    async def obter_usuario_por_email(self, email: str) -> Usuario | None:
        return await self.db.scalar(select(Usuario).where(Usuario.email == email))

    async def adicionar_usuario(self, usuario: Usuario) -> Usuario:
        self.db.add(usuario)
        await self.db.flush()
        return usuario

    # ---------- Sessões ----------

    async def obter_sessao_por_hash(self, token_hash: str) -> Sessao | None:
        # `for update`: dois refresh simultâneos com o mesmo token não geram dois pares
        return await self.db.scalar(
            select(Sessao).where(Sessao.token_hash == token_hash).with_for_update()
        )

    async def adicionar_sessao(self, sessao: Sessao) -> Sessao:
        self.db.add(sessao)
        await self.db.flush()
        return sessao

    async def revogar_sessoes_do_usuario(self, usuario_id: uuid.UUID, agora: datetime) -> None:
        await self.db.execute(
            update(Sessao)
            .where(Sessao.usuario_id == usuario_id, Sessao.revogada_em.is_(None))
            .values(revogada_em=agora)
        )

    async def commit(self) -> None:
        await self.db.commit()
