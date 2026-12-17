"""Acesso a disciplinas, professores atribuídos, matrículas e tutores.

Tudo sob RLS: as consultas não filtram por escola, quem filtra é o banco.
Nomes e e-mails vêm de `usuarios` (tabela global), sempre juntados a uma
tabela da escola ativa.
"""

import uuid
from datetime import datetime

from sqlalchemy import Row, func, select

from app.core.ordenacao import por_nome
from app.database.repository import RepositorioBase
from app.modules.auth.models import Usuario
from app.modules.disciplinas.models import Disciplina, DisciplinaProfessor, Matricula, Tutor


class DisciplinaRepository(RepositorioBase):
    # ---------- Disciplinas ----------

    async def obter(self, disciplina_id: uuid.UUID, travar: bool = False) -> Disciplina | None:
        consulta = select(Disciplina).where(Disciplina.id == disciplina_id)
        if travar:
            consulta = consulta.with_for_update()
        return await self.db.scalar(consulta)

    async def obter_por_codigo_acesso(self, codigo: str) -> Disciplina | None:
        # citext: a comparação ignora maiúsculas e minúsculas
        return await self.db.scalar(select(Disciplina).where(Disciplina.codigo_acesso == codigo))

    async def codigo_acesso_em_uso(self, codigo: str, exceto: uuid.UUID | None = None) -> bool:
        consulta = select(Disciplina.id).where(Disciplina.codigo_acesso == codigo)
        if exceto is not None:
            consulta = consulta.where(Disciplina.id != exceto)
        return await self.db.scalar(consulta.limit(1)) is not None

    async def listar(
        self, arquivada: bool | None, ids: list[uuid.UUID] | None = None
    ) -> list[Disciplina]:
        """Disciplinas da escola ativa. `ids` restringe a lista (professor, aluno)."""
        consulta = select(Disciplina).order_by(por_nome(Disciplina.nome), Disciplina.periodo)
        if ids is not None:
            consulta = consulta.where(Disciplina.id.in_(ids))
        if arquivada is not None:
            consulta = consulta.where(Disciplina.arquivada.is_(arquivada))
        return list(await self.db.scalars(consulta))

    async def contar(self, arquivada: bool | None) -> int:
        consulta = select(func.count()).select_from(Disciplina)
        if arquivada is not None:
            consulta = consulta.where(Disciplina.arquivada.is_(arquivada))
        return await self.db.scalar(consulta) or 0

    async def listar_arquivadas_antes(self, corte: datetime) -> list[Disciplina]:
        return list(
            await self.db.scalars(
                select(Disciplina).where(Disciplina.arquivada.is_(True), Disciplina.arquivada_em < corte)
            )
        )

    # ---------- Professores (RF-14) ----------

    async def ids_professores(self, disciplina_id: uuid.UUID) -> set[uuid.UUID]:
        return set(
            await self.db.scalars(
                select(DisciplinaProfessor.usuario_id).where(
                    DisciplinaProfessor.disciplina_id == disciplina_id
                )
            )
        )

    async def ids_disciplinas_do_professor(self, usuario_id: uuid.UUID) -> list[uuid.UUID]:
        return list(
            await self.db.scalars(
                select(DisciplinaProfessor.disciplina_id).where(DisciplinaProfessor.usuario_id == usuario_id)
            )
        )

    async def listar_professores(self, disciplina_ids: list[uuid.UUID]) -> list[Row]:
        if not disciplina_ids:
            return []
        return list(
            await self.db.execute(
                select(DisciplinaProfessor.disciplina_id, Usuario.id, Usuario.nome, Usuario.email)
                .join(Usuario, Usuario.id == DisciplinaProfessor.usuario_id)
                .where(DisciplinaProfessor.disciplina_id.in_(disciplina_ids))
                .order_by(por_nome(Usuario.nome), Usuario.email)
            )
        )

    async def obter_atribuicao(
        self, disciplina_id: uuid.UUID, usuario_id: uuid.UUID
    ) -> DisciplinaProfessor | None:
        return await self.db.get(DisciplinaProfessor, (disciplina_id, usuario_id))

    async def remover(self, objeto: DisciplinaProfessor) -> None:
        await self.db.delete(objeto)
        await self.db.flush()

    # ---------- Matrículas (RF-45, RN-02) ----------

    async def obter_matricula(
        self, disciplina_id: uuid.UUID, usuario_id: uuid.UUID, travar: bool = False
    ) -> Matricula | None:
        consulta = select(Matricula).where(
            Matricula.disciplina_id == disciplina_id, Matricula.usuario_id == usuario_id
        )
        if travar:
            consulta = consulta.with_for_update()
        return await self.db.scalar(consulta)

    async def ids_disciplinas_matriculado(self, usuario_id: uuid.UUID) -> list[uuid.UUID]:
        """Só matrículas ativas (RF-28, RN-02)."""
        return list(
            await self.db.scalars(
                select(Matricula.disciplina_id).where(
                    Matricula.usuario_id == usuario_id, Matricula.ativa.is_(True)
                )
            )
        )

    async def contar_alunos_ativos(self, disciplina_ids: list[uuid.UUID]) -> dict[uuid.UUID, int]:
        if not disciplina_ids:
            return {}
        linhas = await self.db.execute(
            select(Matricula.disciplina_id, func.count())
            .where(Matricula.disciplina_id.in_(disciplina_ids), Matricula.ativa.is_(True))
            .group_by(Matricula.disciplina_id)
        )
        return {disciplina_id: total for disciplina_id, total in linhas}

    async def listar_alunos(self, disciplina_id: uuid.UUID, ativa: bool | None) -> list[Row]:
        consulta = (
            select(
                Matricula.usuario_id,
                Usuario.nome,
                Usuario.email,
                Matricula.criado_em.label("entrou_em"),
                Matricula.ativa,
                Matricula.removida_em,
            )
            .join(Usuario, Usuario.id == Matricula.usuario_id)
            .where(Matricula.disciplina_id == disciplina_id)
            .order_by(por_nome(Usuario.nome), Usuario.email)
        )
        if ativa is not None:
            consulta = consulta.where(Matricula.ativa.is_(ativa))
        return list(await self.db.execute(consulta))

    # ---------- Tutor (UC-12) ----------

    async def obter_tutor(self, disciplina_id: uuid.UUID) -> Tutor | None:
        return await self.db.get(Tutor, disciplina_id)

    async def nomes_tutores(self, disciplina_ids: list[uuid.UUID]) -> dict[uuid.UUID, str]:
        if not disciplina_ids:
            return {}
        linhas = await self.db.execute(
            select(Tutor.disciplina_id, Tutor.nome).where(Tutor.disciplina_id.in_(disciplina_ids))
        )
        return {disciplina_id: nome for disciplina_id, nome in linhas}

    # ---------- Escrita ----------

    async def adicionar(self, objeto: Disciplina | DisciplinaProfessor | Matricula | Tutor) -> None:
        self.db.add(objeto)
        await self.db.flush()
        await self.db.refresh(objeto)

    async def flush(self) -> None:
        await self.db.flush()
