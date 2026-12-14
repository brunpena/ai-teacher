"""Rotas de materiais da disciplina (UC-13, UC-14, RF-21, RF-22, RF-23).

Enviar e remover: só o professor atribuído (`material:criar`, `material:remover`).
Ver a lista, o status e baixar o arquivo: admin da escola e professor atribuído
(`material:ver`). A checagem fina fica no `DisciplinaService`.
"""

import uuid

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import require
from app.core.tenancy import Tenant
from app.database import get_db
from app.modules.materiais.schemas import (
    DownloadUrlOut,
    MaterialConfirmar,
    MaterialOut,
    UploadUrlOut,
    UploadUrlPedido,
)
from app.modules.materiais.service import MaterialService

router = APIRouter(prefix="/disciplinas/{disciplina_id}/materiais", tags=["materiais"])


def get_service(db: AsyncSession = Depends(get_db)) -> MaterialService:
    return MaterialService(db)


@router.post("/upload-url", response_model=UploadUrlOut)
async def gerar_upload(
    disciplina_id: uuid.UUID,
    dados: UploadUrlPedido,
    tenant: Tenant = Depends(require("material:criar")),
    service: MaterialService = Depends(get_service),
):
    """Passo 1 do envio: valida o arquivo e devolve a URL para o `PUT` direto no storage."""
    return await service.gerar_upload(tenant, disciplina_id, dados)


@router.post("", response_model=MaterialOut, status_code=status.HTTP_201_CREATED)
async def confirmar(
    disciplina_id: uuid.UUID,
    dados: MaterialConfirmar,
    tenant: Tenant = Depends(require("material:criar")),
    service: MaterialService = Depends(get_service),
):
    """Passo 2: o arquivo já está no storage. Cria o material "pendente" e começa o processamento."""
    return await service.confirmar(tenant, disciplina_id, dados)


@router.get("", response_model=list[MaterialOut])
async def listar(
    disciplina_id: uuid.UUID,
    tenant: Tenant = Depends(require("material:ver")),
    service: MaterialService = Depends(get_service),
):
    return await service.listar(tenant, disciplina_id)


@router.get("/{material_id}", response_model=MaterialOut)
async def detalhar(
    disciplina_id: uuid.UUID,
    material_id: uuid.UUID,
    tenant: Tenant = Depends(require("material:ver")),
    service: MaterialService = Depends(get_service),
):
    """Status do processamento (o front consulta a cada poucos segundos até "pronto" ou "erro")."""
    return await service.detalhar(tenant, disciplina_id, material_id)


@router.get("/{material_id}/download-url", response_model=DownloadUrlOut)
async def url_download(
    disciplina_id: uuid.UUID,
    material_id: uuid.UUID,
    tenant: Tenant = Depends(require("material:ver")),
    service: MaterialService = Depends(get_service),
):
    return await service.url_download(tenant, disciplina_id, material_id)


@router.delete("/{material_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remover(
    disciplina_id: uuid.UUID,
    material_id: uuid.UUID,
    tenant: Tenant = Depends(require("material:remover")),
    service: MaterialService = Depends(get_service),
):
    await service.remover(tenant, disciplina_id, material_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
