import uuid
from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.modules.escolas.schemas import EscolaResumo, normalizar_email


class LoginEntrada(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    senha: str = Field(min_length=1, max_length=200)

    @field_validator("email")
    @classmethod
    def _normalizar_email(cls, valor: str) -> str:
        return valor.strip().lower()


class RefreshEntrada(BaseModel):
    refresh_token: str = Field(min_length=10, max_length=200)


class ConviteToken(BaseModel):
    """O token vai no corpo, não na URL, para não aparecer em logs de acesso."""

    token: str = Field(min_length=10, max_length=200)


class AceitarConvite(ConviteToken):
    """UC-01. Conta nova: nome, senha e aceite do termo. Conta existente: só a senha atual."""

    nome: str | None = Field(default=None, max_length=120)
    senha: str = Field(min_length=1, max_length=200)
    aceite_termos: bool = False

    @field_validator("nome")
    @classmethod
    def _limpar_nome(cls, valor: str | None) -> str | None:
        return valor.strip() if valor else valor


class ConviteInfo(BaseModel):
    """O que a tela do convite precisa: de qual escola, para qual e-mail e se a conta já existe."""

    escola: EscolaResumo
    email: str
    papel: str
    expira_em: datetime
    conta_existente: bool


class UsuarioOut(BaseModel):
    id: uuid.UUID
    nome: str
    email: str
    email_verificado: bool


class SessaoOut(BaseModel):
    """Quem está logado e em qual escola: base para o front escolher a navegação (RF-06)."""

    usuario: UsuarioOut
    escola: EscolaResumo | None
    papel: str | None
    is_superadmin: bool


class TokensOut(BaseModel):
    access_token: str
    refresh_token: str
    access_expira_em: datetime
    refresh_expira_em: datetime
    sessao: SessaoOut


# ---------- Recuperação de senha e verificação de e-mail (UC-03, RF-04, RF-05) ----------


class EsqueciSenha(BaseModel):
    email: str = Field(min_length=3, max_length=254)

    @field_validator("email")
    @classmethod
    def _normalizar_email(cls, valor: str) -> str:
        return valor.strip().lower()


class TokenEmailEntrada(BaseModel):
    """O token do link vai no corpo, não na URL da API, para não aparecer em logs de acesso."""

    token: str = Field(min_length=10, max_length=200)


class RedefinirSenha(TokenEmailEntrada):
    # O mínimo vem de `senha_min_caracteres` e é conferido no service (RNF-16)
    senha: str = Field(min_length=1, max_length=200)


class MensagemOut(BaseModel):
    mensagem: str


class ReenvioOut(BaseModel):
    """`enviado` falso: o link foi gerado, mas a fila de e-mail falhou. Dá para pedir de novo."""

    enviado: bool


# ---------- Entrar na disciplina com código e senha, sem sessão (UC-24, RF-01, RF-44) ----------


class _CodigoDisciplina(BaseModel):
    codigo: str = Field(min_length=1, max_length=40)
    senha_disciplina: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=254)
    # O mínimo vem de `senha_min_caracteres` e é conferido no service (RNF-16)
    senha: str = Field(min_length=1, max_length=200)
    aceite_termos: bool = False


class CadastroPorCodigo(_CodigoDisciplina):
    """Visitante sem conta: cria a conta de aluno, entra na escola e na disciplina de uma vez."""

    nome: str = Field(min_length=2, max_length=120)

    @field_validator("nome", mode="before")
    @classmethod
    def _limpar_nome(cls, valor: object) -> object:
        return valor.strip() if isinstance(valor, str) else valor

    @field_validator("email")
    @classmethod
    def _normalizar_email(cls, valor: str) -> str:
        return normalizar_email(valor)


class EntradaPorCodigo(_CodigoDisciplina):
    """Quem já tem conta (de outra escola, por exemplo): confirma com a senha da conta."""

    @field_validator("email")
    @classmethod
    def _normalizar_email(cls, valor: str) -> str:
        return valor.strip().lower()


class TokensComDisciplina(TokensOut):
    disciplina_id: uuid.UUID


# ---------- Exclusão de conta (RNF-05) ----------


class ExcluirConta(BaseModel):
    """A senha atual confirma que é o dono da conta quem pede a exclusão."""

    senha: str = Field(min_length=1, max_length=200)
