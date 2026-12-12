"""Rotas de autenticação. O SvelteKit chama estas rotas e guarda os tokens em cookies httpOnly.

Não usam `get_tenant`: ainda não há sessão. A escola vem do `X-Escola-Slug`
(subdomínio) e o vínculo é conferido no service antes de emitir o token. No
convite, o service prende a sessão a essa escola antes de buscar (RLS).
"""

from fastapi import APIRouter, Depends, Header, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import AccessClaims
from app.core.tenancy import get_claims
from app.database import get_db
from app.modules.auth.schemas import (
    AceitarConvite,
    ConviteInfo,
    ConviteToken,
    LoginEntrada,
    RefreshEntrada,
    SessaoOut,
    TokensOut,
)
from app.modules.auth.service import AuthService, Origem

router = APIRouter(prefix="/auth", tags=["auth"])


def get_service(db: AsyncSession = Depends(get_db)) -> AuthService:
    return AuthService(db)


def get_origem(
    request: Request,
    escola_slug: str | None = Header(default=None, alias="X-Escola-Slug"),
    user_agent: str | None = Header(default=None),
) -> Origem:
    # O IP real chega pelo X-Forwarded-For do SvelteKit (uvicorn com --proxy-headers)
    ip = request.client.host if request.client else None
    return Origem(escola_slug=escola_slug, ip=ip, user_agent=user_agent)


@router.post("/login", response_model=TokensOut)
async def login(
    dados: LoginEntrada,
    origem: Origem = Depends(get_origem),
    service: AuthService = Depends(get_service),
):
    return await service.login(dados.email, dados.senha, origem)


@router.post("/refresh", response_model=TokensOut)
async def renovar(
    dados: RefreshEntrada,
    origem: Origem = Depends(get_origem),
    service: AuthService = Depends(get_service),
):
    return await service.renovar(dados.refresh_token, origem)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def sair(dados: RefreshEntrada, service: AuthService = Depends(get_service)):
    await service.sair(dados.refresh_token)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/convites/consultar", response_model=ConviteInfo)
async def ver_convite(
    dados: ConviteToken,
    origem: Origem = Depends(get_origem),
    service: AuthService = Depends(get_service),
):
    return await service.ver_convite(dados.token, origem)


@router.post("/convites/aceitar", response_model=TokensOut)
async def aceitar_convite(
    dados: AceitarConvite,
    origem: Origem = Depends(get_origem),
    service: AuthService = Depends(get_service),
):
    return await service.aceitar_convite(dados, origem)


@router.get("/me", response_model=SessaoOut)
async def sessao_atual(
    claims: AccessClaims = Depends(get_claims),
    service: AuthService = Depends(get_service),
):
    return await service.sessao_atual(claims)
