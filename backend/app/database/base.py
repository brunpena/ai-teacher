"""Base declarativa compartilhada por todos os `models.py` dos módulos."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
