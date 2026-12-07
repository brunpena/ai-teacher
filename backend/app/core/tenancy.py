"""Identificação da escola ativa em cada requisição.

O SvelteKit descobre a escola pelo subdomínio e envia `X-Escola-Slug`. O
access token traz a escola em que o usuário entrou (`esc`) e o papel dele
nela. As duas precisam bater: um token da UTFPR não serve em ifpr.aivo.app.

O papel vem do token (emitido só depois de conferir o vínculo em
`escola_membros`). Remover alguém da escola vale no próximo refresh, em
até `ACCESS_TOKEN_EXPIRE_MINUTES`.
"""

from dataclasses import dataclass
from uuid import UUID

from fastapi import Depends, Header
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, NotFoundError, UnauthorizedError
from app.core.security import AccessClaims, decodificar_access_token
from app.database import definir_escola_ativa, get_db


@dataclass(frozen=True)
class Tenant:
    escola_id: UUID
    escola_slug: str
    usuario_id: UUID
    papel: str


def get_claims(authorization: str | None = Header(default=None)) -> AccessClaims:
    """Usuário autenticado, a partir do `Authorization: Bearer` enviado pelo SvelteKit."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise UnauthorizedError("Faça login para continuar.", code="NAO_AUTENTICADO")
    return decodificar_access_token(authorization[7:].strip())


async def get_tenant(
    claims: AccessClaims = Depends(get_claims),
    escola_slug: str | None = Header(default=None, alias="X-Escola-Slug"),
    db: AsyncSession = Depends(get_db),
) -> Tenant:
    """Escola ativa da requisição. Também prende a sessão do banco a ela (RLS)."""
    if not escola_slug:
        raise ForbiddenError("Escola não informada.", code="ESCOLA_NAO_INFORMADA")

    # `escolas` é global (sem RLS), então a busca funciona antes de definir o tenant.
    escola = (
        await db.execute(
            text("select id, ativa from escolas where slug = :slug"),
            {"slug": escola_slug.lower()},
        )
    ).first()
    if escola is None or not escola.ativa:
        raise NotFoundError("Escola não encontrada.", code="ESCOLA_NAO_ENCONTRADA")

    if claims.escola_id != escola.id or not claims.papel:
        raise ForbiddenError("Sua sessão não pertence a esta escola.", code="ESCOLA_DIFERENTE")

    await definir_escola_ativa(db, escola.id, claims.usuario_id)
    return Tenant(
        escola_id=escola.id,
        escola_slug=escola_slug.lower(),
        usuario_id=claims.usuario_id,
        papel=claims.papel,
    )


def require_superadmin(claims: AccessClaims = Depends(get_claims)) -> AccessClaims:
    if not claims.is_superadmin:
        raise ForbiddenError("Acesso restrito ao superadmin.", code="SOMENTE_SUPERADMIN")
    return claims
