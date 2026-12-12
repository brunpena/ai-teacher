"""Entrada e saída das rotas de superadmin: reaproveita os schemas de `escolas`."""

from app.modules.escolas.schemas import EscolaCadastrada, EscolaCadastrar, EscolaNaLista, EscolaOut

__all__ = ["EscolaCadastrada", "EscolaCadastrar", "EscolaNaLista", "EscolaOut"]
