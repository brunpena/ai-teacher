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
