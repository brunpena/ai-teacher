import uuid
from datetime import datetime

from app.modules.escolas.models import Convite, EscolaMembro

# Subdomínios que não podem virar escola. Igual a SUBDOMINIOS_RESERVADOS em
# frontend/src/lib/escola.ts: `admin` é o painel do superadmin.
SLUGS_RESERVADOS = frozenset({"www", "admin", "api"})


def vinculo_permite_entrar(vinculo: EscolaMembro | None) -> bool:
    """Membro desativado (RF-16) perde o acesso, mas o histórico continua."""
    return vinculo is not None and vinculo.ativo


def slug_reservado(slug: str) -> bool:
    return slug in SLUGS_RESERVADOS


def convite_pendente(convite: Convite, agora: datetime) -> bool:
    """Ainda pode ser aceito: não foi usado e não venceu (RN-09)."""
    return convite.aceito_em is None and convite.expira_em > agora


def status_do_convite(convite: Convite, agora: datetime) -> str:
    """Situação mostrada ao admin: pendente, aceito ou expirado (RF-12)."""
    if convite.aceito_em is not None:
        return "aceito"
    return "pendente" if convite.expira_em > agora else "expirado"


def motivo_para_nao_desativar(
    alvo_id: uuid.UUID, ator_id: uuid.UUID, alvo_papel: str, alvo_ativo: bool, admins_ativos: int
) -> str | None:
    """Código do erro se o membro não pode ser desativado, ou None se pode (RF-16).

    O admin não desativa a si mesmo, e a escola nunca fica sem admin ativo.
    Quem já está inativo não entra na regra: desativar de novo não muda nada.
    """
    if not alvo_ativo:
        return None
    if alvo_id == ator_id:
        return "NAO_PODE_DESATIVAR_A_SI_MESMO"
    if alvo_papel == "admin" and admins_ativos <= 1:
        return "ULTIMO_ADMIN"
    return None
