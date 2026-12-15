"""Consultas próprias do superadmin. Os dados das escolas vêm pelos services dos outros
módulos (EscolaService, EstatisticaService)."""

from datetime import UTC, datetime

from sqlalchemy import literal_column
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.auth.models import Usuario


class SuperadminRepository:
    def __init__(self, db_admin: AsyncSession):
        self.db = db_admin

    async def garantir_superadmin(self, email: str, nome: str, senha_hash: str) -> bool:
        """Cria o superadmin ou, se o e-mail já existe, marca como superadmin e reativa.

        A senha de uma conta existente não muda. Um `on conflict` só, para que várias
        réplicas da API subindo juntas não criem a conta duas vezes. Devolve True se criou.
        """
        comando = (
            insert(Usuario)
            .values(
                email=email,
                nome=nome,
                senha_hash=senha_hash,
                is_superadmin=True,
                email_verificado_em=datetime.now(UTC),
            )
            .on_conflict_do_update(
                index_elements=[Usuario.email],
                set_={"is_superadmin": True, "ativo": True},
            )
            # xmax = 0 só na linha recém-inserida
            .returning(literal_column("xmax = 0"))
        )
        criado = (await self.db.execute(comando)).scalar_one()
        await self.db.commit()
        return bool(criado)
