"""Rotas de escolas, membros e convites (UC-08, RF-11, RF-12, RF-16).

Ainda sem rotas próprias: o EscolaService atende o login e o cadastro de
escolas do superadmin (módulo `superadmin`). Os convites do admin entram no
próximo passo da fase 2.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/escolas", tags=["escolas"])
