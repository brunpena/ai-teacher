"""Regras do painel que não dependem do banco.

Quem pode ver o painel de uma disciplina (admin da escola ou professor
atribuído, RN-03) é conferido pelo `DisciplinaService.obter_para_gerenciar`.
"""

from app.core.exceptions import AppError


def garantir_periodo_permitido(dias: int, permitidos: list[int]) -> None:
    """Só os períodos do arquivo de limites (`PERIODOS_PAINEL_DIAS`, UC-16)."""
    if dias not in permitidos:
        opcoes = " ou ".join(str(p) for p in sorted(permitidos))
        raise AppError(f"Período inválido. Escolha {opcoes} dias.", code="PERIODO_INVALIDO")
