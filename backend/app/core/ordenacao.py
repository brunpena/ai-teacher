"""Ordem alfabética de nomes em português, igual em qualquer Postgres.

A collation padrão do banco vem do sistema operacional (glibc) e muda de versão para
versão: umas ignoram a pontuação, outras não, e com `C` o "Ágata" vai para depois do
"Zeca". A collation ICU `pt-BR-x-icu` vem com o Postgres (Docker e Supabase) e dá a
mesma ordem em todo lugar: sem diferença de maiúsculas, acentos junto da letra base.
"""

from sqlalchemy import ColumnElement
from sqlalchemy.orm import InstrumentedAttribute

COLLATION_PT_BR = "pt-BR-x-icu"


def por_nome(coluna: InstrumentedAttribute[str] | ColumnElement[str]) -> ColumnElement[str]:
    """Expressão para o `order_by` que põe os nomes em ordem alfabética do português."""
    return coluna.collate(COLLATION_PT_BR)
