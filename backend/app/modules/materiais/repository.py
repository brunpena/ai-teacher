"""Acesso a materiais e trechos (chunks). Tudo sob RLS: quem filtra a escola é o banco."""

import uuid
from collections.abc import Iterable

from sqlalchemy import and_, delete, func, insert, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.materiais.models import Chunk, Material


# RN-19: o aluno vê o arquivo em Listas, em Acompanhamento ou, se liberada, em Provas antigas
_PUBLICADO = or_(
    Material.em_listas.is_(True),
    Material.em_acompanhamento.is_(True),
    and_(Material.em_provas_antigas.is_(True), Material.prova_visivel_aluno.is_(True)),
)


class MaterialRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # ---------- Materiais ----------

    async def obter(self, material_id: uuid.UUID, travar: bool = False) -> Material | None:
        consulta = select(Material).where(Material.id == material_id)
        if travar:
            consulta = consulta.with_for_update()
        return await self.db.scalar(consulta)

    async def existe(self, material_id: uuid.UUID) -> bool:
        return await self.db.scalar(select(Material.id).where(Material.id == material_id)) is not None

    async def listar(self, disciplina_id: uuid.UUID) -> list[Material]:
        return list(
            await self.db.scalars(
                select(Material)
                .where(Material.disciplina_id == disciplina_id)
                .order_by(Material.criado_em.desc(), Material.titulo)
            )
        )

    async def listar_publicados(self, disciplina_id: uuid.UUID) -> list[Material]:
        """O que o aluno vê (RN-19): listas, acompanhamento e provas antigas liberadas."""
        return list(
            await self.db.scalars(
                select(Material)
                .where(Material.disciplina_id == disciplina_id, _PUBLICADO)
                .order_by(Material.criado_em.desc(), Material.titulo)
            )
        )

    async def contar(self, disciplina_id: uuid.UUID) -> int:
        return await self.db.scalar(
            select(func.count()).select_from(Material).where(Material.disciplina_id == disciplina_id)
        )

    async def obter_por_sha256(self, disciplina_id: uuid.UUID, sha256: str) -> Material | None:
        return await self.db.scalar(
            select(Material)
            .where(Material.disciplina_id == disciplina_id, Material.sha256 == sha256)
            .order_by(Material.criado_em)
            .limit(1)
        )

    async def ids_existentes(self, ids: Iterable[uuid.UUID]) -> set[uuid.UUID]:
        ids = list(ids)
        if not ids:
            return set()
        return set(await self.db.scalars(select(Material.id).where(Material.id.in_(ids))))

    async def contar_prontos(self, disciplina_ids: list[uuid.UUID]) -> dict[uuid.UUID, int]:
        """Materiais do tutor com status "pronto" por disciplina (RN-10). Disciplina sem nenhum
        não aparece. Arquivo fora do tutor (só em listas, por exemplo) não libera o tutor."""
        if not disciplina_ids:
            return {}
        linhas = await self.db.execute(
            select(Material.disciplina_id, func.count())
            .where(
                Material.disciplina_id.in_(disciplina_ids),
                Material.no_tutor.is_(True),
                Material.status == "pronto",
            )
            .group_by(Material.disciplina_id)
        )
        return {disciplina_id: total for disciplina_id, total in linhas}

    async def adicionar(self, material: Material) -> Material:
        self.db.add(material)
        await self.db.flush()
        await self.db.refresh(material)
        return material

    async def remover(self, material_id: uuid.UUID) -> None:
        """Apaga o material; os trechos saem junto (on delete cascade)."""
        await self.db.execute(delete(Material).where(Material.id == material_id))
        await self.db.flush()

    # ---------- Trechos (UC-22) ----------

    async def apagar_trechos(self, material_id: uuid.UUID) -> None:
        await self.db.execute(delete(Chunk).where(Chunk.material_id == material_id))

    async def adicionar_trechos(self, linhas: list[dict]) -> None:
        if linhas:
            await self.db.execute(insert(Chunk), linhas)

    async def contar_trechos(self, material_id: uuid.UUID) -> int:
        return await self.db.scalar(
            select(func.count()).select_from(Chunk).where(Chunk.material_id == material_id)
        )

    # ---------- Transação ----------

    async def flush(self) -> None:
        await self.db.flush()

    async def commit(self) -> None:
        await self.db.commit()

    async def rollback(self) -> None:
        await self.db.rollback()
