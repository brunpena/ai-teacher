import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.ai.protecao import limpar_invisiveis


class ConversaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    disciplina_id: uuid.UUID
    titulo: str | None
    teste: bool
    # Arquivo aberto ao lado do chat quando a conversa começou (UC-27)
    material_id: uuid.UUID | None = None
    criado_em: datetime
    atualizado_em: datetime


class ConversaCriar(BaseModel):
    """Corpo opcional de POST /conversas. Com `material_id`, a conversa é sobre o arquivo que o
    aluno está vendo (lista, material de acompanhamento ou prova liberada, UC-27)."""

    material_id: uuid.UUID | None = None


class FonteOut(BaseModel):
    """Fonte de uma resposta (RF-31, UC-19). `removido`: o material saiu da disciplina (RN-12)."""

    chunk_id: int | None = None
    material_id: uuid.UUID
    titulo: str
    pagina: int | None = None
    removido: bool = False


class MensagemOut(BaseModel):
    id: int
    autor: Literal["aluno", "tutor"]
    conteudo: str
    fontes: list[FonteOut]
    avaliacao: int | None
    criado_em: datetime
    # Pergunta do aluno que ficou sem resposta por falha do provedor (UC-18): pode tentar de novo
    pode_tentar_novamente: bool = False


class MensagemEnviar(BaseModel):
    # O tamanho máximo vem de MAX_CARACTERES_MENSAGEM e é conferido no service (RNF-16)
    conteudo: str = Field(min_length=1)

    @field_validator("conteudo", mode="before")
    @classmethod
    def _limpar(cls, valor: object) -> object:
        # Invisíveis (zero-width, bidi) escondem instruções e driblam filtros; uma mensagem
        # feita só deles fica vazia e cai no min_length
        return limpar_invisiveis(valor).strip() if isinstance(valor, str) else valor


class AvaliacaoEnviar(BaseModel):
    valor: Literal[1, -1]  # útil / não útil (RF-33)


class AvaliacaoOut(BaseModel):
    mensagem_id: int
    avaliacao: int
