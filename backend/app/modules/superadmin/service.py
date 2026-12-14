import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.escolas.service import EscolaService
from app.modules.estatisticas.schemas import UsoPorEscola
from app.modules.estatisticas.service import EstatisticaService
from app.modules.superadmin.schemas import EscolaCadastrada, EscolaCadastrar, EscolaNaLista, EscolaOut


class SuperadminService:
    """Painel global. Recebe a sessão de `get_admin_db`, que ignora o RLS."""

    def __init__(self, db_admin: AsyncSession):
        self.escolas = EscolaService(db_admin)
        self.estatisticas = EstatisticaService(db_admin)

    async def listar_escolas(self) -> list[EscolaNaLista]:
        return [
            EscolaNaLista(
                **EscolaOut.model_validate(escola).model_dump(),
                admins=admins,
                convites_admin_pendentes=convites,
            )
            for escola, admins, convites in await self.escolas.listar_com_resumo()
        ]

    async def cadastrar_escola(self, dados: EscolaCadastrar, superadmin_id: uuid.UUID) -> EscolaCadastrada:
        escola, convite, enviado = await self.escolas.cadastrar(
            dados.nome, dados.slug, dados.email_admin, criado_por=superadmin_id
        )
        return EscolaCadastrada.model_validate(
            {"escola": escola, "convite": convite, "convite_enviado": enviado}, from_attributes=True
        )

    async def uso_por_escola(self, dias: int | None) -> UsoPorEscola:
        """Custo de IA por escola e por aluno ativo (RNF-11)."""
        return await self.estatisticas.uso_por_escola(dias)
