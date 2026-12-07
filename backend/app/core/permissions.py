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
    "admin": frozenset(
        {
            "escola:gerenciar",
            "membro:ver",
            "membro:convidar",
            "membro:gerenciar",
            "disciplina:ver",
            "disciplina:criar",
            "disciplina:editar",
            "matricula:gerenciar",
            "tutor:configurar",
            "material:ver",
            "material:criar",
            "estatisticas:disciplina",
            "estatisticas:escola",
        }
    ),
    "professor": frozenset(
        {
            "disciplina:ver",
            "disciplina:editar",
            "matricula:gerenciar",
            "tutor:configurar",
            "material:ver",
            "material:criar",
            "estatisticas:disciplina",
        }
    ),
    "aluno": frozenset(
        {
            "disciplina:ver",
            "chat:usar",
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
