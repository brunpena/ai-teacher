from app.modules.escolas.models import EscolaMembro


def vinculo_permite_entrar(vinculo: EscolaMembro | None) -> bool:
    """Membro desativado (RF-16) perde o acesso, mas o histórico continua."""
    return vinculo is not None and vinculo.ativo
