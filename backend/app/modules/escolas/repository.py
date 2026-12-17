import uuid
from datetime import datetime

from sqlalchemy import Row, func, select, update

from app.core.ordenacao import por_nome
from app.database.repository import RepositorioBase
from app.modules.auth.models import Sessao, Usuario
from app.modules.escolas.models import Convite, Escola, EscolaMembro


class EscolaRepository(RepositorioBase):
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

    # ---------- Convites do admin (sob RLS: só a escola ativa) ----------

    async def obter_convite(self, convite_id: uuid.UUID) -> Convite | None:
        return await self.db.scalar(select(Convite).where(Convite.id == convite_id).with_for_update())

    async def convites_em_aberto(self, emails: list[str]) -> dict[str, Convite]:
        """Convites não aceitos (pendentes ou vencidos) para estes e-mails, travados para renovar."""
        convites = await self.db.scalars(
            select(Convite)
            .where(Convite.email.in_(emails), Convite.aceito_em.is_(None))
            .with_for_update()
        )
        return {convite.email.lower(): convite for convite in convites}

    async def emails_de_membros_ativos(self, escola_id: uuid.UUID, emails: list[str]) -> set[str]:
        resultado = await self.db.scalars(
            select(Usuario.email)
            .join(EscolaMembro, EscolaMembro.usuario_id == Usuario.id)
            .where(
                EscolaMembro.escola_id == escola_id,
                EscolaMembro.ativo.is_(True),
                Usuario.email.in_(emails),
            )
        )
        return {email.lower() for email in resultado}

    async def listar_convites(self, status: str | None, agora: datetime) -> list[Convite]:
        consulta = select(Convite).order_by(Convite.criado_em.desc(), Convite.email)
        if status == "aceito":
            consulta = consulta.where(Convite.aceito_em.is_not(None))
        elif status == "pendente":
            consulta = consulta.where(Convite.aceito_em.is_(None), Convite.expira_em > agora)
        elif status == "expirado":
            consulta = consulta.where(Convite.aceito_em.is_(None), Convite.expira_em <= agora)
        return list(await self.db.scalars(consulta))

    # ---------- Membros do admin (sob RLS). O filtro por escola é explícito: a política
    # `membro_proprio` também deixa o admin ler os próprios vínculos em outras escolas ----------

    async def listar_membros(
        self, escola_id: uuid.UUID, papel: str | None, ativo: bool | None
    ) -> list[Row]:
        consulta = (
            select(
                EscolaMembro.usuario_id,
                Usuario.nome,
                Usuario.email,
                EscolaMembro.papel,
                EscolaMembro.ativo,
                EscolaMembro.criado_em,
            )
            .join(Usuario, Usuario.id == EscolaMembro.usuario_id)
            .where(EscolaMembro.escola_id == escola_id)
            .order_by(por_nome(Usuario.nome), Usuario.email)
        )
        if papel is not None:
            consulta = consulta.where(EscolaMembro.papel == papel)
        if ativo is not None:
            consulta = consulta.where(EscolaMembro.ativo.is_(ativo))
        return list(await self.db.execute(consulta))

    async def contar_membros_ativos(self, escola_id: uuid.UUID) -> dict[str, int]:
        """Membros ativos por papel, sem ler nome nem e-mail (visão geral do admin)."""
        linhas = await self.db.execute(
            select(EscolaMembro.papel, func.count())
            .where(EscolaMembro.escola_id == escola_id, EscolaMembro.ativo.is_(True))
            .group_by(EscolaMembro.papel)
        )
        return {papel: total for papel, total in linhas}

    async def contar_convites_pendentes(self, agora: datetime) -> int:
        return await self.db.scalar(
            select(func.count())
            .select_from(Convite)
            .where(Convite.aceito_em.is_(None), Convite.expira_em > agora)
        ) or 0

    async def obter_membro_travado(self, escola_id: uuid.UUID, usuario_id: uuid.UUID) -> EscolaMembro | None:
        return await self.db.scalar(
            select(EscolaMembro)
            .where(EscolaMembro.escola_id == escola_id, EscolaMembro.usuario_id == usuario_id)
            .with_for_update()
        )

    async def contar_admins_ativos_travados(self, escola_id: uuid.UUID) -> int:
        """Trava os admins ativos: duas desativações simultâneas não deixam a escola sem admin."""
        ids = await self.db.scalars(
            select(EscolaMembro.usuario_id)
            .where(
                EscolaMembro.escola_id == escola_id,
                EscolaMembro.papel == "admin",
                EscolaMembro.ativo.is_(True),
            )
            .with_for_update()
        )
        return len(list(ids))

    async def revogar_sessoes_da_escola(
        self, usuario_id: uuid.UUID, escola_id: uuid.UUID, agora: datetime
    ) -> None:
        """Só as sessões abertas nesta escola. As de outras escolas do usuário continuam valendo."""
        await self.db.execute(
            update(Sessao)
            .where(
                Sessao.usuario_id == usuario_id,
                Sessao.escola_id == escola_id,
                Sessao.revogada_em.is_(None),
            )
            .values(revogada_em=agora)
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
