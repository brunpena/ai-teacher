"""Rotas de disciplinas, professores, acesso, alunos e tutor (UC-09, UC-10, UC-12, UC-17, UC-24).

Todas dependem de `require(...)`: a sessão fica presa à escola do subdomínio
(RLS). A checagem fina (professor atribuído, matrícula ativa) fica no service,
pelas policies do módulo. A entrada de quem ainda não tem conta (ou não tem
vínculo com a escola) fica no módulo auth (`/auth/disciplina/*`).
"""

import uuid

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import require
from app.core.tenancy import Tenant
from app.database import get_db
from app.modules.disciplinas.schemas import (
    AcessoAtualizar,
    AcessoOut,
    AlunoNaDisciplina,
    AtribuirProfessor,
    DisciplinaAtualizar,
    DisciplinaCriada,
    DisciplinaCriar,
    DisciplinaDetalhe,
    DisciplinaOut,
    EntrarComCodigo,
    ProfessorOut,
    SenhaAcessoOut,
    SenhaAcessoTrocar,
    TutorConfigurar,
    TutorOut,
)
from app.modules.disciplinas.service import DisciplinaService

router = APIRouter(prefix="/disciplinas", tags=["disciplinas"])


def get_service(db: AsyncSession = Depends(get_db)) -> DisciplinaService:
    return DisciplinaService(db)


# ---------- Disciplinas (UC-09, UC-17) ----------


@router.get("", response_model=list[DisciplinaOut])
async def listar(
    arquivada: bool | None = None,
    com_professores: bool = False,
    tenant: Tenant = Depends(require("disciplina:ver")),
    service: DisciplinaService = Depends(get_service),
):
    """Admin: todas da escola. Professor: as suas. Aluno: as com matrícula ativa (RF-28).

    Com `com_professores`, cada linha traz os professores (o e-mail só para quem gerencia).
    """
    return await service.listar(tenant, arquivada, com_professores)


@router.post("", response_model=DisciplinaCriada, status_code=status.HTTP_201_CREATED)
async def criar(
    dados: DisciplinaCriar,
    tenant: Tenant = Depends(require("disciplina:criar")),
    service: DisciplinaService = Depends(get_service),
):
    return await service.criar(tenant, dados)


@router.post("/entrar", response_model=DisciplinaOut)
async def entrar(
    request: Request,
    dados: EntrarComCodigo,
    tenant: Tenant = Depends(require("disciplina:entrar")),
    service: DisciplinaService = Depends(get_service),
):
    """UC-24: aluno logado entra com o código e a senha da disciplina."""
    ip = request.client.host if request.client else None
    return await service.entrar(tenant, dados.codigo, dados.senha, ip)


@router.get("/{disciplina_id}", response_model=DisciplinaDetalhe)
async def detalhar(
    disciplina_id: uuid.UUID,
    tenant: Tenant = Depends(require("disciplina:ver")),
    service: DisciplinaService = Depends(get_service),
):
    return await service.detalhar(tenant, disciplina_id)


@router.patch("/{disciplina_id}", response_model=DisciplinaDetalhe)
async def atualizar(
    disciplina_id: uuid.UUID,
    dados: DisciplinaAtualizar,
    tenant: Tenant = Depends(require("disciplina:editar")),
    service: DisciplinaService = Depends(get_service),
):
    return await service.atualizar(tenant, disciplina_id, dados)


@router.post("/{disciplina_id}/arquivar", response_model=DisciplinaDetalhe)
async def arquivar(
    disciplina_id: uuid.UUID,
    tenant: Tenant = Depends(require("disciplina:arquivar")),
    service: DisciplinaService = Depends(get_service),
):
    return await service.arquivar(tenant, disciplina_id)


@router.post("/{disciplina_id}/desarquivar", response_model=DisciplinaDetalhe)
async def desarquivar(
    disciplina_id: uuid.UUID,
    tenant: Tenant = Depends(require("disciplina:arquivar")),
    service: DisciplinaService = Depends(get_service),
):
    return await service.desarquivar(tenant, disciplina_id)


# ---------- Professores (RF-14) ----------


@router.post("/{disciplina_id}/professores", response_model=list[ProfessorOut])
async def atribuir_professor(
    disciplina_id: uuid.UUID,
    dados: AtribuirProfessor,
    tenant: Tenant = Depends(require("disciplina:atribuir_professor")),
    service: DisciplinaService = Depends(get_service),
):
    return await service.atribuir_professor(tenant, disciplina_id, dados.usuario_id)


@router.delete("/{disciplina_id}/professores/{usuario_id}", response_model=list[ProfessorOut])
async def remover_professor(
    disciplina_id: uuid.UUID,
    usuario_id: uuid.UUID,
    tenant: Tenant = Depends(require("disciplina:atribuir_professor")),
    service: DisciplinaService = Depends(get_service),
):
    return await service.remover_professor(tenant, disciplina_id, usuario_id)


# ---------- Código e senha de acesso (UC-10, RF-15, RF-45) ----------


@router.get("/{disciplina_id}/acesso", response_model=AcessoOut)
async def ver_acesso(
    disciplina_id: uuid.UUID,
    tenant: Tenant = Depends(require("disciplina:acesso")),
    service: DisciplinaService = Depends(get_service),
):
    return await service.ver_acesso(tenant, disciplina_id)


@router.patch("/{disciplina_id}/acesso", response_model=AcessoOut)
async def atualizar_acesso(
    disciplina_id: uuid.UUID,
    dados: AcessoAtualizar,
    tenant: Tenant = Depends(require("disciplina:acesso")),
    service: DisciplinaService = Depends(get_service),
):
    return await service.atualizar_acesso(tenant, disciplina_id, dados)


@router.post("/{disciplina_id}/acesso/senha", response_model=SenhaAcessoOut)
async def trocar_senha(
    disciplina_id: uuid.UUID,
    dados: SenhaAcessoTrocar,
    tenant: Tenant = Depends(require("disciplina:acesso")),
    service: DisciplinaService = Depends(get_service),
):
    return await service.trocar_senha(tenant, disciplina_id, dados.senha)


# ---------- Alunos (RF-45) ----------


@router.get("/{disciplina_id}/alunos", response_model=list[AlunoNaDisciplina])
async def listar_alunos(
    disciplina_id: uuid.UUID,
    ativa: bool | None = None,
    tenant: Tenant = Depends(require("matricula:gerenciar")),
    service: DisciplinaService = Depends(get_service),
):
    return await service.listar_alunos(tenant, disciplina_id, ativa)


@router.post("/{disciplina_id}/alunos/{usuario_id}/remover", response_model=AlunoNaDisciplina)
async def remover_aluno(
    disciplina_id: uuid.UUID,
    usuario_id: uuid.UUID,
    tenant: Tenant = Depends(require("matricula:gerenciar")),
    service: DisciplinaService = Depends(get_service),
):
    return await service.remover_aluno(tenant, disciplina_id, usuario_id)


@router.post("/{disciplina_id}/alunos/{usuario_id}/readmitir", response_model=AlunoNaDisciplina)
async def readmitir_aluno(
    disciplina_id: uuid.UUID,
    usuario_id: uuid.UUID,
    tenant: Tenant = Depends(require("matricula:gerenciar")),
    service: DisciplinaService = Depends(get_service),
):
    return await service.readmitir_aluno(tenant, disciplina_id, usuario_id)


# ---------- Tutor (UC-12) ----------


@router.get("/{disciplina_id}/tutor", response_model=TutorOut)
async def ver_tutor(
    disciplina_id: uuid.UUID,
    tenant: Tenant = Depends(require("tutor:ver")),
    service: DisciplinaService = Depends(get_service),
):
    return await service.ver_tutor(tenant, disciplina_id)


@router.put("/{disciplina_id}/tutor", response_model=TutorOut)
async def configurar_tutor(
    disciplina_id: uuid.UUID,
    dados: TutorConfigurar,
    tenant: Tenant = Depends(require("tutor:configurar")),
    service: DisciplinaService = Depends(get_service),
):
    return await service.configurar_tutor(tenant, disciplina_id, dados)
