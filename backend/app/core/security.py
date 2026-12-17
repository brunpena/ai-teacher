"""Senhas (Argon2), access token (JWT) e tokens opacos (refresh, e-mail, convite)."""

import hashlib
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from functools import lru_cache
from uuid import UUID

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from app.config import get_limits, get_settings
from app.core.exceptions import UnauthorizedError

_hasher = PasswordHasher()


# ---------- Senhas ----------


def hash_senha(senha: str) -> str:
    return _hasher.hash(senha)


def verificar_senha(senha: str, senha_hash: str) -> bool:
    try:
        return _hasher.verify(senha_hash, senha)
    except (VerificationError, InvalidHashError):
        return False


def senha_precisa_rehash(senha_hash: str) -> bool:
    return _hasher.check_needs_rehash(senha_hash)


@lru_cache
def hash_ficticio() -> str:
    """Hash para conferir quando a conta ou o código não existe: a resposta leva o mesmo tempo
    do Argon2 e não revela se o e-mail ou o código existe."""
    return hash_senha("senha-ficticia-para-igualar-o-tempo")


# ---------- Access token (JWT) ----------


@dataclass(frozen=True)
class AccessClaims:
    usuario_id: UUID
    escola_id: UUID | None  # None = sessão sem escola ativa (ex.: superadmin no painel global)
    papel: str | None
    is_superadmin: bool


def criar_access_token(
    usuario_id: UUID,
    escola_id: UUID | None,
    papel: str | None,
    is_superadmin: bool = False,
) -> str:
    settings = get_settings()
    agora = datetime.now(UTC)
    payload = {
        "sub": str(usuario_id),
        "esc": str(escola_id) if escola_id else None,
        "papel": papel,
        "sa": is_superadmin,
        "iat": agora,
        "exp": agora + timedelta(minutes=get_limits().access_token_expire_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decodificar_access_token(token: str) -> AccessClaims:
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except jwt.ExpiredSignatureError as exc:
        raise UnauthorizedError("Sessão expirada.", code="TOKEN_EXPIRED") from exc
    except jwt.InvalidTokenError as exc:
        raise UnauthorizedError("Token inválido.", code="TOKEN_INVALID") from exc
    return AccessClaims(
        usuario_id=UUID(payload["sub"]),
        escola_id=UUID(payload["esc"]) if payload.get("esc") else None,
        papel=payload.get("papel"),
        is_superadmin=bool(payload.get("sa")),
    )


# ---------- Tokens opacos ----------


def gerar_token_opaco() -> tuple[str, str]:
    """Gera um token aleatório e o seu hash. O token vai para o usuário; só o hash vai para o banco."""
    token = secrets.token_urlsafe(32)
    return token, hash_token(token)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
