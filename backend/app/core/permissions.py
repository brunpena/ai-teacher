"""Mapa de papel -> ações dentro de uma escola.

Esta é a checagem grossa, feita na rota: "um professor pode criar material?".
A checagem fina, que depende do recurso ("este professor dá aula NESTA
disciplina?"), fica no `policies.py` do módulo.
"""

from collections.abc import Callable

from fastapi import Depends

from app.core.exceptions import ForbiddenError
from app.core.tenancy import Tenant, get_tenant

PERMISSOES: dict[str, frozenset[str]] = {
    # O admin não configura tutor nem envia material: não é professor da disciplina
    # (RN-14: um papel por escola). Ele vê tudo da escola (RN-03).
    "admin": frozenset(
        {
            "escola:gerenciar",
            "membro:ver",
            "membro:convidar",
            "membro:gerenciar",
            "disciplina:ver",
            "disciplina:criar",
            "disciplina:editar",
            "disciplina:arquivar",
            "disciplina:atribuir_professor",
            "disciplina:acesso",
            "matricula:gerenciar",
            "tutor:ver",
            "material:ver",
            "estatisticas:disciplina",
            "estatisticas:escola",
        }
    ),
    # Sempre só nas disciplinas a que foi atribuído (RN-03), conferido no policies.py
    "professor": frozenset(
        {
            "disciplina:ver",
            "disciplina:acesso",
            "matricula:gerenciar",
            "tutor:ver",
            "tutor:configurar",
            "tutor:testar",
            "material:ver",
            "material:criar",
            "material:remover",
            "estatisticas:disciplina",
        }
    ),
    # Sempre só nas disciplinas com matrícula ativa (RN-02), conferido no policies.py
    "aluno": frozenset(
        {
            "disciplina:ver",
            "disciplina:entrar",
            "chat:usar",
            "material:ver_publicados",  # listas, acompanhamento e provas liberadas (RN-19)
        }
    ),
}


def pode(papel: str | None, acao: str) -> bool:
    return acao in PERMISSOES.get(papel or "", frozenset())


def require(acao: str) -> Callable[..., Tenant]:
    """Dependência de rota: `tenant: Tenant = Depends(require("material:criar"))`."""

    def _dependencia(tenant: Tenant = Depends(get_tenant)) -> Tenant:
        if not pode(tenant.papel, acao):
            raise ForbiddenError("Seu papel nesta escola não permite esta ação.", code="SEM_PERMISSAO")
        return tenant

    return _dependencia
