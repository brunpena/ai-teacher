"""Tipos de campo reutilizáveis nos schemas (Pydantic).

Cada um junta o tipo com a limpeza que ele sempre leva, para os schemas não repetirem
o mesmo `field_validator`. Limites de tamanho continuam no `Field(...)` de cada schema.
"""

import re
from typing import Annotated

from pydantic import AfterValidator, BeforeValidator

# Conferência básica de formato; o convite por e-mail confirma que o endereço existe
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def aparar(valor: object) -> object:
    """Tira espaços das pontas de um texto; outros valores passam como vieram."""
    return valor.strip() if isinstance(valor, str) else valor


def aparar_ou_nulo(valor: object) -> object:
    """Como `aparar`, mas texto vazio vira None (campo opcional não informado)."""
    return (valor.strip() or None) if isinstance(valor, str) else valor


def minusculo(valor: object) -> object:
    return valor.strip().lower() if isinstance(valor, str) else valor


def normalizar_email(valor: str) -> str:
    valor = valor.strip().lower()
    if not _EMAIL.match(valor):
        raise ValueError("E-mail inválido.")
    return valor


# Texto com as pontas aparadas antes de conferir o tamanho
Texto = Annotated[str, BeforeValidator(aparar)]
# Texto opcional: vazio vira None
TextoOpcional = Annotated[str | None, BeforeValidator(aparar_ou_nulo)]
# Só aparado e em minúsculas: login e "esqueci a senha" não revelam se o formato é válido
EmailDigitado = Annotated[str, BeforeValidator(minusculo)]
# Aparado, em minúsculas e com formato conferido: cadastro e convite
Email = Annotated[str, AfterValidator(normalizar_email)]
