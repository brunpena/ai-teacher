"""Quem pode fazer o quê com uma disciplina. Funções puras: recebem o tenant e o que já foi lido.

A rota confere o papel (`require(...)`); aqui fica a checagem que depende do
recurso: o professor só nas disciplinas a que foi atribuído (RN-03) e o aluno
só nas disciplinas com matrícula ativa (RN-02). O admin vê todas da escola.
"""

import re
import secrets
import unicodedata
import uuid

from app.core.exceptions import ConflictError, ForbiddenError
from app.core.tenancy import Tenant
from app.modules.disciplinas.models import Disciplina, Matricula

# Caracteres sem ambiguidade na leitura (sem 0/O, 1/I/L): o código é ditado em sala
_ALFABETO_CODIGO = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
# Senha gerada em minúsculas: mais fácil de digitar no celular
_ALFABETO_SENHA = "abcdefghjkmnpqrstuvwxyz23456789"
_TAMANHO_SUFIXO_CODIGO = 4  # formato do código gerado (ex.: LP-7K2Q), não é limite de uso
_PALAVRAS_IGNORADAS = frozenset({"de", "da", "do", "das", "dos", "e", "a", "o", "em", "para", "com"})

# Código de acesso: letras, números e hífen, começando e terminando com letra ou número (ex.: LP-2027-1)
FORMATO_CODIGO_ACESSO = re.compile(r"^[A-Z0-9](?:[A-Z0-9-]{1,18}[A-Z0-9])$")


# ---------- Papéis sobre a disciplina ----------


def eh_professor_da_disciplina(tenant: Tenant, professores: set[uuid.UUID]) -> bool:
    return tenant.papel == "professor" and tenant.usuario_id in professores


def pode_gerenciar(tenant: Tenant, professores: set[uuid.UUID]) -> bool:
    """Admin da escola ou professor atribuído (acesso, alunos, painel, ver materiais e tutor)."""
    return tenant.papel == "admin" or eh_professor_da_disciplina(tenant, professores)


def matricula_ativa(matricula: Matricula | None) -> bool:
    return matricula is not None and matricula.ativa


def pode_ver(tenant: Tenant, professores: set[uuid.UUID], matricula: Matricula | None) -> bool:
    if tenant.papel == "aluno":
        return matricula_ativa(matricula)
    return pode_gerenciar(tenant, professores)


def garantir_professor_da_disciplina(tenant: Tenant, professores: set[uuid.UUID]) -> None:
    """Só o professor atribuído (configurar e testar o tutor, enviar e remover material)."""
    if not eh_professor_da_disciplina(tenant, professores):
        raise ForbiddenError("Você não é professor desta disciplina.", code="NAO_E_PROFESSOR_DA_DISCIPLINA")


def garantir_pode_gerenciar(tenant: Tenant, professores: set[uuid.UUID]) -> None:
    if not pode_gerenciar(tenant, professores):
        raise ForbiddenError("Você não é professor desta disciplina.", code="NAO_E_PROFESSOR_DA_DISCIPLINA")


def garantir_matricula_ativa(tenant: Tenant, matricula: Matricula | None) -> None:
    """RN-02: o aluno só usa disciplinas em que tem matrícula ativa."""
    if tenant.papel != "aluno" or not matricula_ativa(matricula):
        raise ForbiddenError("Você não está matriculado nesta disciplina.", code="SEM_MATRICULA")


def garantir_pode_ver(tenant: Tenant, professores: set[uuid.UUID], matricula: Matricula | None) -> None:
    if tenant.papel == "aluno":
        garantir_matricula_ativa(tenant, matricula)
    else:
        garantir_pode_gerenciar(tenant, professores)


def garantir_nao_arquivada(disciplina: Disciplina) -> None:
    """RN-11: disciplina arquivada fica somente leitura."""
    if disciplina.arquivada:
        raise ConflictError(
            "Esta disciplina está arquivada e só pode ser consultada.", code="DISCIPLINA_ARQUIVADA"
        )


# ---------- Tutor (RN-10) ----------


def tutor_liberado(materiais_prontos: int) -> bool:
    """O tutor só aparece aos alunos com ao menos um material pronto (RN-10, RF-25)."""
    return materiais_prontos > 0


# ---------- Código e senha de acesso (RF-15, RN-16) ----------


def normalizar_codigo_acesso(codigo: str) -> str:
    return codigo.strip().upper()


def codigo_acesso_valido(codigo: str) -> bool:
    return bool(FORMATO_CODIGO_ACESSO.match(codigo))


def gerar_codigo_acesso(nome: str) -> str:
    """Iniciais do nome + sufixo aleatório legível. Ex.: "Lógica de Programação" -> LP-7K2Q."""
    sem_acento = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode()
    palavras = [p for p in re.split(r"[^A-Za-z0-9]+", sem_acento) if p]
    iniciais = "".join(p[0] for p in palavras if p.lower() not in _PALAVRAS_IGNORADAS)[:3].upper()
    sufixo = "".join(secrets.choice(_ALFABETO_CODIGO) for _ in range(_TAMANHO_SUFIXO_CODIGO))
    return f"{iniciais or 'D'}-{sufixo}"


def gerar_senha_acesso(tamanho: int) -> str:
    return "".join(secrets.choice(_ALFABETO_SENHA) for _ in range(tamanho))


def motivo_para_nao_matricular(disciplina: Disciplina) -> str | None:
    """Código do erro se a disciplina não aceita entradas novas agora, ou None (RN-11, RN-16)."""
    if disciplina.arquivada:
        return "DISCIPLINA_ARQUIVADA"
    if not disciplina.entradas_abertas:
        return "ENTRADAS_FECHADAS"
    return None
