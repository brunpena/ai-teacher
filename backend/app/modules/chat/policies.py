"""Quem pode fazer o quê com conversas e mensagens (funções puras).

O papel já foi conferido na rota (`chat:usar`, `tutor:testar`) e a disciplina no
`DisciplinaService` (matrícula ativa, professor atribuído). Aqui fica o que depende
da conversa e da mensagem.
"""

import uuid

from app.core.exceptions import AppError, ConflictError, NotFoundError
from app.core.tenancy import Tenant
from app.modules.chat.models import Conversa, Mensagem


def garantir_dono_da_conversa(
    tenant: Tenant, conversa: Conversa | None, disciplina_id: uuid.UUID, teste: bool
) -> Conversa:
    """Só o dono vê e usa a conversa. Conversa de outra pessoa, de outra disciplina ou do
    outro modo (aluno x área de teste) dá 404, para não revelar que ela existe."""
    if (
        conversa is None
        or conversa.aluno_id != tenant.usuario_id
        or conversa.disciplina_id != disciplina_id
        or conversa.teste != teste
    ):
        raise NotFoundError("Conversa não encontrada.", code="CONVERSA_NAO_ENCONTRADA")
    return conversa


def garantir_mensagem_da_conversa(mensagem: Mensagem | None, conversa: Conversa) -> Mensagem:
    if mensagem is None or mensagem.conversa_id != conversa.id:
        raise NotFoundError("Mensagem não encontrada.", code="MENSAGEM_NAO_ENCONTRADA")
    return mensagem


def garantir_tamanho_da_mensagem(conteudo: str, maximo: int) -> None:
    if len(conteudo) > maximo:
        raise AppError(
            f"A mensagem passou do limite de {maximo} caracteres. Divida a dúvida em partes menores.",
            code="MENSAGEM_LONGA",
        )


def garantir_resposta_do_tutor(mensagem: Mensagem) -> None:
    """UC-20: só a resposta do tutor é avaliada, nunca a pergunta do aluno."""
    if mensagem.autor != "tutor":
        raise AppError("Só as respostas do tutor podem ser avaliadas.", code="SO_RESPOSTA_DO_TUTOR")


def garantir_pode_tentar_novamente(mensagem: Mensagem, ultima: Mensagem | None) -> None:
    """UC-18: só a última pergunta da conversa, que ficou sem resposta, é gerada de novo."""
    if mensagem.autor != "aluno" or ultima is None or ultima.id != mensagem.id:
        raise ConflictError(
            "Esta pergunta já foi respondida ou não é a última da conversa.",
            code="NAO_PODE_TENTAR_NOVAMENTE",
        )
