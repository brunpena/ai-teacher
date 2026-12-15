"""Rotas do acervo da disciplina (UC-13, UC-14, UC-25, UC-26, RF-21 a RF-23, RF-46, RF-47).

Enviar, ligar/desligar destinos e remover: só o professor atribuído
(`material:criar`, `material:remover`). Ver a lista, o status e baixar o arquivo:
admin da escola e professor atribuído (`material:ver`). Aluno com matrícula
ativa: só o que está publicado, em `/publicados` (`material:ver_publicados`, RN-19).
A checagem fina fica no `DisciplinaService`.
"""

import uuid

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import require
from app.core.tenancy import Tenant
from app.database import get_db
from app.modules.materiais.schemas import (
    DownloadUrlOut,
    MaterialAtualizar,
    MaterialConfirmar,
    MaterialOut,
    MaterialPublicadoOut,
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


# ---------- Aluno (UC-26, RN-19). Antes de /{material_id}, que pegaria "publicados" ----------


@router.get("/publicados", response_model=list[MaterialPublicadoOut])
async def listar_publicados(
    disciplina_id: uuid.UUID,
    tenant: Tenant = Depends(require("material:ver_publicados")),
    service: MaterialService = Depends(get_service),
):
    """Listas, materiais de acompanhamento e provas antigas liberadas pelo professor."""
    return await service.listar_publicados(tenant, disciplina_id)


@router.get("/publicados/{material_id}", response_model=MaterialPublicadoOut)
async def detalhar_publicado(
    disciplina_id: uuid.UUID,
    material_id: uuid.UUID,
    tenant: Tenant = Depends(require("material:ver_publicados")),
    service: MaterialService = Depends(get_service),
):
    return await service.detalhar_publicado(tenant, disciplina_id, material_id)


@router.get("/publicados/{material_id}/download-url", response_model=DownloadUrlOut)
async def url_download_publicado(
    disciplina_id: uuid.UUID,
    material_id: uuid.UUID,
    tenant: Tenant = Depends(require("material:ver_publicados")),
    service: MaterialService = Depends(get_service),
):
    return await service.url_download_publicado(tenant, disciplina_id, material_id)


# ---------- Professor e admin ----------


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


@router.patch("/{material_id}", response_model=MaterialOut)
async def atualizar(
    disciplina_id: uuid.UUID,
    material_id: uuid.UUID,
    dados: MaterialAtualizar,
    tenant: Tenant = Depends(require("material:criar")),
    service: MaterialService = Depends(get_service),
):
    """UC-25: liga ou desliga destinos (tutor, listas, acompanhamento, provas antigas) e corrige título e tipo."""
    return await service.atualizar(tenant, disciplina_id, material_id, dados)


@router.delete("/{material_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remover(
    disciplina_id: uuid.UUID,
    material_id: uuid.UUID,
    tenant: Tenant = Depends(require("material:remover")),
    service: MaterialService = Depends(get_service),
):
    await service.remover(tenant, disciplina_id, material_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
