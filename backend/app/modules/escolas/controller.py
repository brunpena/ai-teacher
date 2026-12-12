"""Rotas de escolas, membros e convites (UC-08, RF-11, RF-12, RF-16).

Ainda sem rotas: o módulo por enquanto só atende o login (EscolaService).
Os convites entram no próximo passo da fase 2.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/escolas", tags=["escolas"])
