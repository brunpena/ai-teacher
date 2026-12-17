"""Rotas do chat com o tutor (UC-15, UC-18, UC-19, UC-20, UC-23).

- Aluno (`chat:usar` + matrícula ativa): `/disciplinas/{id}/conversas/...`
- Professor na área de teste (`tutor:testar` + professor atribuído):
  `/disciplinas/{id}/teste/conversas/...`, conversas com `teste = true`, que funcionam
  antes de o tutor ser liberado e ficam fora do limite diário e do painel.

Enviar a mensagem e tentar de novo respondem em SSE (`text/event-stream`), com os
eventos `inicio`, `token`, `substituir`, `fontes`, `fim` e `erro`. `substituir` troca o
texto já mostrado (a resposta começou a revelar o prompt e foi cortada). Recusas antes do
stream (matrícula, disciplina arquivada, limite diário, resposta em andamento na mesma
conversa...) voltam como JSON comum.
"""

import json
import uuid
from collections.abc import AsyncIterator

from fastapi import APIRouter, Depends, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import require
from app.core.tenancy import Tenant
from app.database import get_db
from app.modules.chat.schemas import (
    AvaliacaoEnviar,
    AvaliacaoOut,
    ConversaCriar,
    ConversaOut,
    MensagemEnviar,
    MensagemOut,
)
from app.modules.chat.service import ChatService, Evento

router = APIRouter(prefix="/disciplinas", tags=["chat"])

_SSE = {200: {"content": {"text/event-stream": {}}, "description": "Eventos SSE da resposta"}}


def get_service(db: AsyncSession = Depends(get_db)) -> ChatService:
    return ChatService(db)


def _sse(eventos: AsyncIterator[Evento]) -> StreamingResponse:
    async def corpo() -> AsyncIterator[str]:
        async for nome, dados in eventos:
            # JSON numa linha só: quebras de linha do texto não quebram o formato do SSE
            yield f"event: {nome}\ndata: {json.dumps(dados, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        corpo(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


# =====================================================================
# Aluno
# =====================================================================


@router.get("/{disciplina_id}/conversas", response_model=list[ConversaOut])
async def listar_conversas(
    disciplina_id: uuid.UUID,
    material_id: uuid.UUID | None = None,
    tenant: Tenant = Depends(require("chat:usar")),
    service: ChatService = Depends(get_service),
):
    """Conversas do próprio aluno, mais recentes primeiro (RF-34). Com `?material_id=`, só as
    feitas com aquele arquivo aberto (UC-27)."""
    return await service.listar_conversas(tenant, disciplina_id, teste=False, material_id=material_id)


@router.post("/{disciplina_id}/conversas", response_model=ConversaOut, status_code=status.HTTP_201_CREATED)
async def criar_conversa(
    disciplina_id: uuid.UUID,
    dados: ConversaCriar | None = None,
    tenant: Tenant = Depends(require("chat:usar")),
    service: ChatService = Depends(get_service),
):
    material_id = dados.material_id if dados else None
    return await service.criar_conversa(tenant, disciplina_id, teste=False, material_id=material_id)


@router.get("/{disciplina_id}/conversas/{conversa_id}/mensagens", response_model=list[MensagemOut])
async def listar_mensagens(
    disciplina_id: uuid.UUID,
    conversa_id: uuid.UUID,
    tenant: Tenant = Depends(require("chat:usar")),
    service: ChatService = Depends(get_service),
):
    """Histórico com as fontes (UC-19); material removido aparece com `removido` (RN-12)."""
    return await service.listar_mensagens(tenant, disciplina_id, conversa_id, teste=False)


@router.post("/{disciplina_id}/conversas/{conversa_id}/mensagens", responses=_SSE)
async def enviar_mensagem(
    disciplina_id: uuid.UUID,
    conversa_id: uuid.UUID,
    dados: MensagemEnviar,
    tenant: Tenant = Depends(require("chat:usar")),
    service: ChatService = Depends(get_service),
):
    """UC-18: pergunta ao tutor; a resposta chega em SSE (RF-30)."""
    return _sse(await service.enviar(tenant, disciplina_id, conversa_id, dados.conteudo, teste=False))


@router.post(
    "/{disciplina_id}/conversas/{conversa_id}/mensagens/{mensagem_id}/tentar-novamente", responses=_SSE
)
async def tentar_novamente(
    disciplina_id: uuid.UUID,
    conversa_id: uuid.UUID,
    mensagem_id: int,
    tenant: Tenant = Depends(require("chat:usar")),
    service: ChatService = Depends(get_service),
):
    """UC-18: gera de novo a resposta da pergunta que ficou sem resposta (não conta no limite)."""
    return _sse(await service.tentar_novamente(tenant, disciplina_id, conversa_id, mensagem_id, teste=False))


@router.post(
    "/{disciplina_id}/conversas/{conversa_id}/mensagens/{mensagem_id}/avaliacao", response_model=AvaliacaoOut
)
async def avaliar(
    disciplina_id: uuid.UUID,
    conversa_id: uuid.UUID,
    mensagem_id: int,
    dados: AvaliacaoEnviar,
    tenant: Tenant = Depends(require("chat:usar")),
    service: ChatService = Depends(get_service),
):
    """UC-20, RF-33: útil (1) ou não útil (-1); pode trocar o voto."""
    return await service.avaliar(tenant, disciplina_id, conversa_id, mensagem_id, dados.valor)


# =====================================================================
# Área de teste do professor (UC-15, RF-24)
# =====================================================================


@router.get("/{disciplina_id}/teste/conversas", response_model=list[ConversaOut])
async def listar_conversas_teste(
    disciplina_id: uuid.UUID,
    tenant: Tenant = Depends(require("tutor:testar")),
    service: ChatService = Depends(get_service),
):
    return await service.listar_conversas(tenant, disciplina_id, teste=True)


@router.post(
    "/{disciplina_id}/teste/conversas", response_model=ConversaOut, status_code=status.HTTP_201_CREATED
)
async def criar_conversa_teste(
    disciplina_id: uuid.UUID,
    tenant: Tenant = Depends(require("tutor:testar")),
    service: ChatService = Depends(get_service),
):
    return await service.criar_conversa(tenant, disciplina_id, teste=True)


@router.get("/{disciplina_id}/teste/conversas/{conversa_id}/mensagens", response_model=list[MensagemOut])
async def listar_mensagens_teste(
    disciplina_id: uuid.UUID,
    conversa_id: uuid.UUID,
    tenant: Tenant = Depends(require("tutor:testar")),
    service: ChatService = Depends(get_service),
):
    return await service.listar_mensagens(tenant, disciplina_id, conversa_id, teste=True)


@router.post("/{disciplina_id}/teste/conversas/{conversa_id}/mensagens", responses=_SSE)
async def enviar_mensagem_teste(
    disciplina_id: uuid.UUID,
    conversa_id: uuid.UUID,
    dados: MensagemEnviar,
    tenant: Tenant = Depends(require("tutor:testar")),
    service: ChatService = Depends(get_service),
):
    return _sse(await service.enviar(tenant, disciplina_id, conversa_id, dados.conteudo, teste=True))


@router.post(
    "/{disciplina_id}/teste/conversas/{conversa_id}/mensagens/{mensagem_id}/tentar-novamente",
    responses=_SSE,
)
async def tentar_novamente_teste(
    disciplina_id: uuid.UUID,
    conversa_id: uuid.UUID,
    mensagem_id: int,
    tenant: Tenant = Depends(require("tutor:testar")),
    service: ChatService = Depends(get_service),
):
    return _sse(await service.tentar_novamente(tenant, disciplina_id, conversa_id, mensagem_id, teste=True))
