"""E-mails transacionais (convites, verificação de e-mail, recuperação de senha).

O próprio backend envia, por SMTP (`smtplib`, da biblioteca padrão), sem
provedor de API no meio. Serve qualquer servidor SMTP: um Postfix próprio, a
caixa institucional da escola ou, no dev, o Mailpit do docker compose
(http://localhost:8025 mostra os e-mails recebidos).

A API não envia durante a requisição: `agendar_email` coloca a tarefa
`enviar_email` na fila e o worker a executa. Assim um servidor SMTP lento não
trava a resposta, e uma falha temporária é tentada de novo.

Sem `SMTP_HOST` (dev sem Mailpit), o worker escreve o e-mail no log em vez de
enviar, para dar para copiar o link. Em produção o host é obrigatório
(`config/settings.py`).
"""

import asyncio
import logging
import smtplib
import ssl
from dataclasses import asdict, dataclass
from email.message import EmailMessage
from email.utils import formatdate, make_msgid, parseaddr
from typing import Any
from urllib.parse import urlsplit, urlunsplit

from arq import Retry

from app.config import Settings, get_limits, get_settings
from app.core.redis import enfileirar

logger = logging.getLogger("app.email")


@dataclass(frozen=True)
class Email:
    para: str
    assunto: str
    texto: str


async def agendar_email(email: Email) -> None:
    """Enfileira o envio. Chame depois do `commit`, para não mandar e-mail de algo que não foi salvo."""
    await enfileirar("enviar_email", asdict(email))


async def enviar_email(ctx: dict[str, Any], dados: dict[str, str]) -> None:
    """Tarefa do worker (registrada em app/worker.py).

    Falha temporária (conexão, timeout, resposta 4xx) volta para a fila, até o
    `max_tries` do worker. Recusa definitiva (5xx, destinatário inválido) não
    adianta repetir: fica registrada no log e a tarefa termina.
    """
    email = Email(**dados)
    settings = get_settings()
    if not settings.smtp_host:
        logger.info(
            "E-mail não enviado (SMTP_HOST vazio). Para: %s | %s\n%s", email.para, email.assunto, email.texto
        )
        return

    try:
        await asyncio.to_thread(_enviar_smtp, montar_mensagem(email, settings), settings)
    except (smtplib.SMTPRecipientsRefused, smtplib.SMTPSenderRefused):
        logger.exception("Servidor SMTP recusou o e-mail para %s", email.para)
    except smtplib.SMTPResponseException as exc:
        if exc.smtp_code >= 500:
            logger.exception("Servidor SMTP recusou o e-mail para %s", email.para)
            return
        raise Retry(defer=_espera(ctx)) from exc
    except OSError as exc:  # sem conexão, timeout, servidor caiu no meio (SMTPException é OSError)
        logger.warning("Falha temporária no SMTP (%s); nova tentativa em breve", exc)
        raise Retry(defer=_espera(ctx)) from exc


def montar_mensagem(email: Email, settings: Settings) -> EmailMessage:
    mensagem = EmailMessage()
    mensagem["From"] = settings.email_remetente
    mensagem["To"] = email.para
    mensagem["Subject"] = email.assunto
    mensagem["Date"] = formatdate(localtime=True)
    # Message-ID no domínio do remetente: servidores de destino desconfiam de e-mail sem ele
    dominio = parseaddr(settings.email_remetente)[1].rpartition("@")[2] or None
    mensagem["Message-ID"] = make_msgid(domain=dominio)
    mensagem.set_content(email.texto)
    return mensagem


def _enviar_smtp(mensagem: EmailMessage, settings: Settings) -> None:
    contexto = ssl.create_default_context()
    timeout = settings.smtp_timeout_seconds
    if settings.smtp_seguranca == "ssl":  # porta 465: TLS desde o início
        conexao = smtplib.SMTP_SSL(settings.smtp_host, settings.smtp_port, timeout=timeout, context=contexto)
    else:
        conexao = smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=timeout)
    with conexao as smtp:
        if settings.smtp_seguranca == "starttls":  # porta 587: começa aberto e sobe para TLS
            smtp.starttls(context=contexto)
        if settings.smtp_usuario:
            smtp.login(settings.smtp_usuario, settings.smtp_senha or "")
        smtp.send_message(mensagem)


def _espera(ctx: dict[str, Any]) -> int:
    """Espera crescente entre as tentativas: 1x, 2x, 3x o valor do arquivo de limites."""
    return get_limits().espera_reenvio_email_segundos * int(ctx.get("job_try", 1))


def link_da_escola(slug: str, caminho: str) -> str:
    """Endereço de uma tela no subdomínio da escola.

    `FRONTEND_URL=https://aivo.app` e `utfpr` viram `https://utfpr.aivo.app/<caminho>`.
    """
    base = urlsplit(get_settings().frontend_url)
    return urlunsplit((base.scheme, f"{slug}.{base.netloc}", caminho, "", ""))
