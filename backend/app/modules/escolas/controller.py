"""Rotas de membros e convites da escola ativa (UC-08, RF-11, RF-12).

Todas dependem de `require(...)`: a sessão do banco fica presa à escola do
subdomínio (RLS), então um admin só vê e mexe nos convites da própria escola.
O login e o cadastro de escolas do superadmin usam o EscolaService por outros
módulos (`auth` e `superadmin`).
"""

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import require
from app.core.tenancy import Tenant
from app.database import get_db
from app.modules.disciplinas.service import DisciplinaService
from app.modules.escolas.schemas import (
    ConvidarMembros,
    ConviteEnviado,
    ConviteNaLista,
    ConvitesCriados,
    ConviteOut,
    EmailRecusado,
    MembroOut,
    PapelMembro,
    ResumoEscola,
    StatusConvite,
)
from app.modules.escolas.service import EscolaService

router = APIRouter(prefix="/escolas", tags=["escolas"])


def get_service(db: AsyncSession = Depends(get_db)) -> EscolaService:
    return EscolaService(db)


def _enviado(convite, enviado: bool) -> ConviteEnviado:
    return ConviteEnviado(**ConviteOut.model_validate(convite).model_dump(), enviado=enviado)


@router.get("/convites", response_model=list[ConviteNaLista])
async def listar_convites(
    status: StatusConvite | None = None,
    tenant: Tenant = Depends(require("membro:ver")),
    service: EscolaService = Depends(get_service),
):
    return [
        ConviteNaLista(
            **ConviteOut.model_validate(convite).model_dump(),
            status=situacao,
            criado_em=convite.criado_em,
            aceito_em=convite.aceito_em,
        )
        for convite, situacao in await service.listar_convites(status)
    ]


@router.post("/convites", response_model=ConvitesCriados)
async def convidar(
    dados: ConvidarMembros,
    tenant: Tenant = Depends(require("membro:convidar")),
    service: EscolaService = Depends(get_service),
):
    convidados, recusados = await service.convidar(
        tenant.escola_id, dados.emails, dados.papel, tenant.usuario_id
    )
    return ConvitesCriados(
        convidados=[_enviado(convite, enviado) for convite, enviado in convidados],
        recusados=[EmailRecusado(email=email, motivo=motivo) for email, motivo in recusados],
    )


@router.post("/convites/{convite_id}/reenviar", response_model=ConviteEnviado)
async def reenviar_convite(
    convite_id: uuid.UUID,
    tenant: Tenant = Depends(require("membro:convidar")),
    service: EscolaService = Depends(get_service),
):
    convite, enviado = await service.reenviar_convite(tenant.escola_id, convite_id)
    return _enviado(convite, enviado)


# ---------- Visão geral do admin ----------


@router.get("/resumo", response_model=ResumoEscola)
async def resumo(
    tenant: Tenant = Depends(require("membro:ver")),
    service: EscolaService = Depends(get_service),
    db: AsyncSession = Depends(get_db),
):
    """Contagens da escola ativa numa chamada leve, no lugar de baixar as listas completas."""
    membros, pendentes = await service.resumo(tenant.escola_id)
    return ResumoEscola(
        membros_ativos=sum(membros.values()),
        professores=membros.get("professor", 0),
        alunos=membros.get("aluno", 0),
        convites_pendentes=pendentes,
        disciplinas_ativas=await DisciplinaService(db).contar_ativas(),
    )


# ---------- Membros (UC-08, RF-16) ----------


@router.get("/membros", response_model=list[MembroOut])
async def listar_membros(
    papel: PapelMembro | None = None,
    ativo: bool | None = None,
    tenant: Tenant = Depends(require("membro:ver")),
    service: EscolaService = Depends(get_service),
):
    return await service.listar_membros(tenant.escola_id, papel, ativo)


@router.post("/membros/{usuario_id}/desativar", response_model=MembroOut)
async def desativar_membro(
    usuario_id: uuid.UUID,
    tenant: Tenant = Depends(require("membro:gerenciar")),
    service: EscolaService = Depends(get_service),
):
    return await service.desativar_membro(tenant.escola_id, usuario_id, tenant.usuario_id)


@router.post("/membros/{usuario_id}/reativar", response_model=MembroOut)
async def reativar_membro(
    usuario_id: uuid.UUID,
    tenant: Tenant = Depends(require("membro:gerenciar")),
    service: EscolaService = Depends(get_service),
):
    return await service.reativar_membro(tenant.escola_id, usuario_id)
