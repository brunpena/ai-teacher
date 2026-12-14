"""Rotas do superadmin: cadastro de escolas e visão global (UC-06, RF-10, RNF-11).

Todas exigem `require_superadmin` e usam `get_admin_db` (sem RLS), porque
atravessam escolas. Nenhuma outra rota pode usar essa sessão.
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import AccessClaims
from app.core.tenancy import require_superadmin
from app.database import get_admin_db
from app.modules.estatisticas.schemas import UsoPorEscola
from app.modules.superadmin.schemas import EscolaCadastrada, EscolaCadastrar, EscolaNaLista
from app.modules.superadmin.service import SuperadminService

router = APIRouter(prefix="/superadmin", tags=["superadmin"], dependencies=[Depends(require_superadmin)])


def get_service(db: AsyncSession = Depends(get_admin_db)) -> SuperadminService:
    return SuperadminService(db)


@router.get("/escolas", response_model=list[EscolaNaLista])
async def listar_escolas(service: SuperadminService = Depends(get_service)):
    return await service.listar_escolas()


@router.post("/escolas", response_model=EscolaCadastrada, status_code=status.HTTP_201_CREATED)
async def cadastrar_escola(
    dados: EscolaCadastrar,
    claims: AccessClaims = Depends(require_superadmin),
    service: SuperadminService = Depends(get_service),
):
    return await service.cadastrar_escola(dados, claims.usuario_id)


@router.get("/uso", response_model=UsoPorEscola)
async def uso_por_escola(
    dias: int | None = Query(default=None, description="Período (PERIODOS_PAINEL_DIAS); padrão: o maior"),
    service: SuperadminService = Depends(get_service),
):
    """RNF-11: tokens de IA e alunos ativos de cada escola, sem as conversas de teste."""
    return await service.uso_por_escola(dias)
