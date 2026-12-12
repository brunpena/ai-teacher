"""Envio de e-mail por SMTP pelo worker (core/email.py), com um servidor SMTP falso."""

import asyncio
import smtplib
from types import SimpleNamespace

import pytest
from arq import Retry

from app.core import email as modulo_email
from app.core.email import Email, enviar_email, montar_mensagem

EMAIL = Email(
    para="diretora@escola.br", assunto="Convite para UTFPR no aivo", texto="Abra o link: https://x/convite/abc"
)


def _settings(**mudancas) -> SimpleNamespace:
    base = {
        "smtp_host": "smtp.escola.br",
        "smtp_port": 587,
        "smtp_usuario": "aivo",
        "smtp_senha": "segredo",
        "smtp_seguranca": "starttls",
        "smtp_timeout_seconds": 5.0,
        "email_remetente": "aivo <nao-responda@aivo.app>",
    }
    return SimpleNamespace(**{**base, **mudancas})


class SmtpFalso:
    """Registra o que o worker fez na conexão; `erro` simula uma falha no envio."""

    instancias: list["SmtpFalso"] = []
    erro: Exception | None = None

    def __init__(self, host, port, timeout=None, context=None):
        self.host, self.port, self.timeout = host, port, timeout
        self.ssl_direto = context is not None
        self.passos: list[str] = []
        self.mensagens = []
        SmtpFalso.instancias.append(self)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.passos.append("quit")

    def starttls(self, context=None):
        self.passos.append("starttls")

    def login(self, usuario, senha):
        self.passos.append(f"login:{usuario}:{senha}")

    def send_message(self, mensagem):
        if SmtpFalso.erro:
            raise SmtpFalso.erro
        self.passos.append("send")
        self.mensagens.append(mensagem)


@pytest.fixture(autouse=True)
def smtp(monkeypatch):
    SmtpFalso.instancias = []
    SmtpFalso.erro = None
    monkeypatch.setattr(smtplib, "SMTP", SmtpFalso)
    monkeypatch.setattr(smtplib, "SMTP_SSL", SmtpFalso)
    return SmtpFalso


def _enviar(monkeypatch, settings, job_try: int = 1) -> None:
    monkeypatch.setattr(modulo_email, "get_settings", lambda: settings)
    asyncio.run(enviar_email({"job_try": job_try}, EMAIL.__dict__))


def test_envia_com_starttls_e_login(monkeypatch, smtp):
    _enviar(monkeypatch, _settings())
    (conexao,) = smtp.instancias
    assert (conexao.host, conexao.port, conexao.ssl_direto) == ("smtp.escola.br", 587, False)
    assert conexao.passos == ["starttls", "login:aivo:segredo", "send", "quit"]

    mensagem = conexao.mensagens[0]
    assert mensagem["To"] == "diretora@escola.br"
    assert mensagem["From"] == "aivo <nao-responda@aivo.app>"
    assert mensagem["Subject"] == "Convite para UTFPR no aivo"
    assert mensagem["Message-ID"].endswith("@aivo.app>")
    assert "https://x/convite/abc" in mensagem.get_content()


def test_ssl_direto_na_porta_465(monkeypatch, smtp):
    _enviar(monkeypatch, _settings(smtp_port=465, smtp_seguranca="ssl"))
    (conexao,) = smtp.instancias
    assert conexao.ssl_direto is True
    assert "starttls" not in conexao.passos


def test_sem_usuario_nao_faz_login(monkeypatch, smtp):
    _enviar(monkeypatch, _settings(smtp_usuario=None, smtp_seguranca="nenhuma"))
    assert smtp.instancias[0].passos == ["send", "quit"]


def test_sem_host_escreve_no_log_e_nao_conecta(monkeypatch, smtp, caplog):
    with caplog.at_level("INFO", logger="app.email"):
        _enviar(monkeypatch, _settings(smtp_host=None))
    assert smtp.instancias == []
    assert "https://x/convite/abc" in caplog.text


@pytest.mark.parametrize(
    "erro",
    [
        smtplib.SMTPServerDisconnected("caiu"),
        ConnectionRefusedError("recusada"),
        TimeoutError("timeout"),
        smtplib.SMTPResponseException(421, b"servico indisponivel"),
    ],
)
def test_falha_temporaria_volta_para_a_fila(monkeypatch, smtp, erro):
    smtp.erro = erro
    monkeypatch.setattr(modulo_email, "get_limits", lambda: SimpleNamespace(espera_reenvio_email_segundos=60))
    with pytest.raises(Retry) as info:
        _enviar(monkeypatch, _settings(), job_try=2)
    assert info.value.defer_score == 120_000  # 2a tentativa: 2 x 60 s, em milissegundos


@pytest.mark.parametrize(
    "erro",
    [
        smtplib.SMTPRecipientsRefused({"diretora@escola.br": (550, b"nao existe")}),
        smtplib.SMTPResponseException(554, b"rejeitado"),
    ],
)
def test_recusa_definitiva_nao_repete(monkeypatch, smtp, erro, caplog):
    smtp.erro = erro
    _enviar(monkeypatch, _settings())  # não levanta: repetir não resolve
    assert "recusou" in caplog.text


def test_message_id_sem_dominio_no_remetente():
    mensagem = montar_mensagem(EMAIL, _settings(email_remetente="aivo"))
    assert mensagem["Message-ID"]
