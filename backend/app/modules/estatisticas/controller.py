"""Painel da disciplina para o professor e o admin (UC-16, RF-38, RF-39).

O uso por escola do superadmin (RNF-11) fica no router de `superadmin`, que
chama o `EstatisticaService` com a sessão sem RLS.
"""

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import require
from app.core.tenancy import Tenant
from app.database import get_db
from app.modules.estatisticas.schemas import PainelDisciplina
from app.modules.estatisticas.service import EstatisticaService

router = APIRouter(prefix="/disciplinas", tags=["estatisticas"])


def get_service(db: AsyncSession = Depends(get_db)) -> EstatisticaService:
    return EstatisticaService(db)


@router.get("/{disciplina_id}/painel", response_model=PainelDisciplina)
async def painel_da_disciplina(
    disciplina_id: uuid.UUID,
    dias: int | None = Query(default=None, description="Período (PERIODOS_PAINEL_DIAS); padrão: o menor"),
    tenant: Tenant = Depends(require("estatisticas:disciplina")),
    service: EstatisticaService = Depends(get_service),
):
    """Sem nome, e-mail ou id de aluno, conversa ou mensagem (RN-08)."""
    return await service.painel(tenant, disciplina_id, dias)
