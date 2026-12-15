import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

NivelAjudaLiteral = Literal["dica", "guiado", "completo"]


def _limpar(valor: object) -> object:
    """Tira espaços das pontas; texto vazio vira None (campo opcional não informado)."""
    if isinstance(valor, str):
        valor = valor.strip()
        return valor or None
    return valor


# ---------- Disciplina (UC-09, RF-13) ----------


class DisciplinaCriar(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    codigo: str | None = Field(default=None, max_length=40)  # código acadêmico (opcional)
    periodo: str | None = Field(default=None, max_length=40)
    descricao: str | None = Field(default=None, max_length=2000)

    @field_validator("nome", "codigo", "periodo", "descricao", mode="before")
    @classmethod
    def _limpar_campos(cls, valor: object) -> object:
        return _limpar(valor)


class DisciplinaAtualizar(BaseModel):
    """Só os campos enviados mudam. Para apagar um campo opcional, envie `null`."""

    nome: str | None = Field(default=None, min_length=2, max_length=120)
    codigo: str | None = Field(default=None, max_length=40)
    periodo: str | None = Field(default=None, max_length=40)
    descricao: str | None = Field(default=None, max_length=2000)

    @field_validator("nome", "codigo", "periodo", "descricao", mode="before")
    @classmethod
    def _limpar_campos(cls, valor: object) -> object:
        return _limpar(valor)


class ProfessorOut(BaseModel):
    usuario_id: uuid.UUID
    nome: str
    email: str | None  # só para admin e professor; o aluno vê o nome


class DisciplinaOut(BaseModel):
    """Linha da lista. `codigo_acesso` e `entradas_abertas` só para admin e professor."""

    id: uuid.UUID
    nome: str
    codigo: str | None
    periodo: str | None
    descricao: str | None
    arquivada: bool
    arquivada_em: datetime | None
    criado_em: datetime
    tutor_nome: str | None
    # RN-10: o aluno só conversa quando há material pronto
    tutor_liberado: bool
    codigo_acesso: str | None = None
    entradas_abertas: bool | None = None


class DisciplinaDetalhe(DisciplinaOut):
    """Detalhe com professores. Contagens só para admin e professor."""

    professores: list[ProfessorOut]
    total_alunos: int | None = None  # matrículas ativas
    materiais_prontos: int | None = None


class DisciplinaCriada(DisciplinaDetalhe):
    # A senha gerada só aparece aqui e na troca de senha: no banco fica só o hash (RN-16)
    senha_acesso: str


class AtribuirProfessor(BaseModel):
    usuario_id: uuid.UUID


# ---------- Código e senha de acesso (UC-10, RF-15, RF-45) ----------


class AcessoOut(BaseModel):
    codigo_acesso: str
    entradas_abertas: bool
    # A senha não volta: só se ela já foi definida
    senha_definida: bool
    # Mínimo da senha definida pelo professor (`SENHA_DISCIPLINA_CARACTERES`), para o front avisar antes
    senha_minimo: int


class AcessoAtualizar(BaseModel):
    codigo_acesso: str | None = Field(default=None, min_length=1, max_length=40)
    entradas_abertas: bool | None = None


class SenhaAcessoTrocar(BaseModel):
    """Sem `senha`: o sistema gera uma. Com `senha`: usa a informada (mínimo do arquivo de limites)."""

    senha: str | None = Field(default=None, max_length=100)

    @field_validator("senha", mode="before")
    @classmethod
    def _limpar_senha(cls, valor: object) -> object:
        return _limpar(valor)


class SenhaAcessoOut(AcessoOut):
    senha_acesso: str


# ---------- Entrar com código e senha (UC-24, RF-44) ----------


class EntrarComCodigo(BaseModel):
    codigo: str = Field(min_length=1, max_length=40)
    senha: str = Field(min_length=1, max_length=100)


# ---------- Alunos da disciplina (RF-45) ----------


class AlunoNaDisciplina(BaseModel):
    usuario_id: uuid.UUID
    nome: str
    email: str
    entrou_em: datetime
    ativa: bool
    removida_em: datetime | None


# ---------- Tutor (UC-12, RF-19, RF-20) ----------


class TutorConfigurar(BaseModel):
    nome: str = Field(min_length=2, max_length=80)
    # O máximo vem de `max_caracteres_instrucoes_tutor` e é conferido no service (RNF-16)
    instrucoes: str = ""
    nivel_ajuda: NivelAjudaLiteral
    nao_resolver_provas: bool = True

    @field_validator("nome", "instrucoes", mode="before")
    @classmethod
    def _tirar_espacos(cls, valor: object) -> object:
        return valor.strip() if isinstance(valor, str) else valor


class TutorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    disciplina_id: uuid.UUID
    nome: str
    instrucoes: str
    nivel_ajuda: NivelAjudaLiteral
    nao_resolver_provas: bool
    atualizado_em: datetime
    # RN-10: liberado aos alunos só com material pronto. Sem material, `aviso` explica
    liberado: bool
    aviso: str | None = None
