"""Recuperar senha e verificar e-mail (UC-03, RF-04, RF-05, RNF-03, RNF-16).

Precisa do Postgres e do Redis do docker compose:

    docker compose -f infra/docker-compose.yml up -d postgres redis migrate
    pytest
"""

import re
from uuid import UUID

import pytest
import redis
from apoio import banco_disponivel, novo_client, rodar
from sqlalchemy import text

from app.config import get_limits, get_settings
from app.core import email as modulo_email
from app.core.security import criar_access_token, gerar_token_opaco, hash_senha
from app.database.session import get_admin_sessionmaker
from app.main import app
from app.modules.auth import service as auth_service


def _redis_disponivel() -> bool:
    try:
        return bool(redis.Redis.from_url(get_settings().redis_url).ping())
    except redis.RedisError:
        return False


pytestmark = pytest.mark.skipif(
    not (banco_disponivel() and _redis_disponivel()),
    reason="Postgres com a migration e Redis não disponíveis",
)

DOMINIO = "@senha-test.br"
ESCOLAS = ("senha-a", "senha-b")
SENHA = "senha-forte-123"
SENHA_NOVA = "outra-senha-forte"
USUARIOS = {
    # chave: (escola do vínculo, papel, e-mail verificado)
    "aluno": ("senha-a", "aluno", True),
    "prof": ("senha-a", "professor", True),
    "novo": ("senha-a", "aluno", False),
    "desativado": ("senha-a", "aluno", True),
    "super": (None, None, True),
}


async def _limpar(s) -> None:
    await s.execute(text("delete from escolas where slug = any(:s)"), {"s": list(ESCOLAS)})
    await s.execute(text("delete from usuarios where email like :d"), {"d": f"%{DOMINIO}"})


@pytest.fixture(scope="module")
def dados() -> dict[str, UUID]:
    senha_hash = hash_senha(SENHA)

    async def _seed() -> dict[str, UUID]:
        async with get_admin_sessionmaker()() as s:
            await _limpar(s)
            ids: dict[str, UUID] = {}
            for slug in ESCOLAS:
                ids[slug] = (
                    await s.execute(
                        text("insert into escolas (nome, slug) values (:n, :s) returning id"),
                        {"n": f"Escola {slug}", "s": slug},
                    )
                ).scalar_one()
            for chave, (slug, papel, verificado) in USUARIOS.items():
                ids[chave] = (
                    await s.execute(
                        text(
                            "insert into usuarios (email, nome, senha_hash, is_superadmin, ativo,"
                            " email_verificado_em, termos_aceitos_em)"
                            " values (:e, :n, :h, :sa, :at, case when :v then now() end, now())"
                            " returning id"
                        ),
                        {
                            "e": f"{chave}{DOMINIO}",
                            "n": f"Nome {chave}",
                            "h": senha_hash,
                            "sa": chave == "super",
                            "at": chave != "desativado",
                            "v": verificado,
                        },
                    )
                ).scalar_one()
                if slug:
                    await s.execute(
                        text("insert into escola_membros values (:e, :u, :p)"),
                        {"e": ids[slug], "u": ids[chave], "p": papel},
                    )
            await s.commit()
            return ids

    async def _teardown() -> None:
        async with get_admin_sessionmaker()() as s:
            await _limpar(s)  # tokens_email e sessoes caem junto (on delete cascade)
            await s.commit()

    yield rodar(_seed())
    rodar(_teardown())


@pytest.fixture(scope="module")
def client():
    with novo_client(app) as c:
        yield c


@pytest.fixture(autouse=True)
def _zerar_tentativas():
    r = redis.Redis.from_url(get_settings().redis_url)
    for padrao in (f"tentativas:login:*{DOMINIO}:*", f"tentativas:email-conta:*{DOMINIO}:*"):
        chaves = list(r.scan_iter(padrao))
        if chaves:
            r.delete(*chaves)


@pytest.fixture
def enviados(monkeypatch) -> list[modulo_email.Email]:
    """Captura os e-mails em vez de enfileirar no Redis."""
    lista: list[modulo_email.Email] = []

    async def _agendar(email: modulo_email.Email) -> None:
        lista.append(email)

    monkeypatch.setattr(auth_service, "agendar_email", _agendar)
    return lista


# ---------- Apoio ----------


def _esqueci(client, email: str, slug: str | None = "senha-a"):
    headers = {"X-Escola-Slug": slug} if slug else {}
    return client.post("/auth/senha/esqueci", json={"email": email}, headers=headers)


def _redefinir(client, token: str, senha: str = SENHA_NOVA):
    return client.post("/auth/senha/redefinir", json={"token": token, "senha": senha})


def _login(client, email: str, senha: str, slug: str = "senha-a"):
    return client.post(
        "/auth/login", json={"email": email, "senha": senha}, headers={"X-Escola-Slug": slug}
    )


def _token_do_email(email: modulo_email.Email, caminho: str) -> str:
    achado = re.search(rf"{caminho}/([A-Za-z0-9_\-]+)", email.texto)
    assert achado, email.texto
    return achado.group(1)


def _linhas(sql: str, **params) -> list:
    async def _executar() -> list:
        async with get_admin_sessionmaker()() as s:
            return list((await s.execute(text(sql), params)).all())

    return rodar(_executar())


def _executar(sql: str, **params) -> None:
    async def _rodar() -> None:
        async with get_admin_sessionmaker()() as s:
            await s.execute(text(sql), params)
            await s.commit()

    rodar(_rodar())


def _token_gravado(dados, chave: str, tipo: str, minutos: float = 30, usado: bool = False) -> str:
    """Grava um token direto no banco e devolve o valor que iria no e-mail."""
    token, token_hash = gerar_token_opaco()
    _executar(
        "insert into tokens_email (usuario_id, tipo, token_hash, expira_em, usado_em)"
        " values (:u, :t, :h, now() + make_interval(mins => :m), case when :x then now() end)",
        u=dados[chave],
        t=tipo,
        h=token_hash,
        m=minutos,
        x=usado,
    )
    return token


def _restaurar_senha(dados, chave: str) -> None:
    _executar("update usuarios set senha_hash = :h where id = :u", h=hash_senha(SENHA), u=dados[chave])


# ---------- Esqueci minha senha ----------


def test_resposta_igual_para_email_existente_e_inexistente(client, dados, enviados):
    existe = _esqueci(client, f"aluno{DOMINIO}")
    nao_existe = _esqueci(client, f"ninguem{DOMINIO}")
    assert existe.status_code == nao_existe.status_code == 202
    assert existe.json() == nao_existe.json()
    assert [e.para for e in enviados] == [f"aluno{DOMINIO}"]


def test_email_de_recuperacao_tem_link_no_subdominio_e_so_o_hash_no_banco(client, dados, enviados):
    assert _esqueci(client, f"  Aluno{DOMINIO} ").status_code == 202
    (email,) = enviados
    assert "senha" in email.assunto.lower()
    assert "/redefinir-senha/" in email.texto and "senha-a." in email.texto
    token = _token_do_email(email, "/redefinir-senha")
    gravados = _linhas(
        "select token_hash from tokens_email where usuario_id = :u and tipo = 'recuperacao'"
        " and usado_em is null",
        u=dados["aluno"],
    )
    assert len(gravados) == 1 and gravados[0][0] != token


def test_nao_envia_para_conta_desativada_nem_de_fora_da_escola(client, dados, enviados):
    assert _esqueci(client, f"desativado{DOMINIO}").status_code == 202
    assert _esqueci(client, f"aluno{DOMINIO}", slug="senha-b").status_code == 202
    assert _esqueci(client, f"aluno{DOMINIO}", slug=None).status_code == 202  # não é superadmin
    assert enviados == []


def test_superadmin_recebe_link_sem_escola(client, dados, enviados):
    assert _esqueci(client, f"super{DOMINIO}", slug=None).status_code == 202
    (email,) = enviados
    assert get_settings().frontend_url.rstrip("/") + "/redefinir-senha/" in email.texto


def test_limite_de_pedidos_por_email_e_ip(client, dados, enviados):
    limite = get_limits().pedidos_email_conta
    for _ in range(limite):
        assert _esqueci(client, f"ninguem{DOMINIO}").status_code == 202
    bloqueado = _esqueci(client, f"ninguem{DOMINIO}")
    assert bloqueado.status_code == 429
    assert bloqueado.json()["code"] == "PEDIDOS_EMAIL_BLOQUEADOS"
    # Conta existente bloqueia do mesmo jeito: o limite não revela se o e-mail existe
    for _ in range(limite):
        _esqueci(client, f"prof{DOMINIO}")
    assert _esqueci(client, f"prof{DOMINIO}").status_code == 429
    assert len(enviados) == limite


def test_pedido_novo_invalida_o_link_anterior(client, dados, enviados):
    _esqueci(client, f"prof{DOMINIO}")
    _esqueci(client, f"prof{DOMINIO}")
    antigo = _token_do_email(enviados[0], "/redefinir-senha")
    novo = _token_do_email(enviados[1], "/redefinir-senha")
    assert _redefinir(client, antigo).status_code == 409
    assert _redefinir(client, novo).status_code == 200
    _restaurar_senha(dados, "prof")


# ---------- Redefinir senha ----------


def test_redefinir_troca_a_senha_e_revoga_todas_as_sessoes(client, dados, enviados):
    sessao = _login(client, f"aluno{DOMINIO}", SENHA)
    assert sessao.status_code == 200
    refresh_antigo = sessao.json()["refresh_token"]

    _esqueci(client, f"aluno{DOMINIO}")
    token = _token_do_email(enviados[0], "/redefinir-senha")
    resposta = _redefinir(client, token)
    assert resposta.status_code == 200

    renovar = client.post(
        "/auth/refresh", json={"refresh_token": refresh_antigo}, headers={"X-Escola-Slug": "senha-a"}
    )
    assert renovar.status_code == 401
    abertas = _linhas(
        "select 1 from sessoes where usuario_id = :u and revogada_em is null", u=dados["aluno"]
    )
    assert abertas == []

    assert _login(client, f"aluno{DOMINIO}", SENHA).status_code == 401
    assert _login(client, f"aluno{DOMINIO}", SENHA_NOVA).status_code == 200

    # Uso único
    reuso = _redefinir(client, token, "mais-uma-senha-nova")
    assert reuso.status_code == 409
    assert reuso.json()["code"] == "TOKEN_JA_USADO"
    _restaurar_senha(dados, "aluno")


def test_redefinir_marca_email_como_verificado(client, dados):
    token = _token_gravado(dados, "novo", "recuperacao")
    assert _redefinir(client, token).status_code == 200
    (linha,) = _linhas("select email_verificado_em from usuarios where id = :u", u=dados["novo"])
    assert linha[0] is not None
    _executar("update usuarios set email_verificado_em = null where id = :u", u=dados["novo"])
    _restaurar_senha(dados, "novo")


def test_redefinir_com_token_inexistente_vencido_ou_usado(client, dados):
    inexistente = _redefinir(client, "token-que-nao-existe-123")
    assert inexistente.status_code == 404
    assert inexistente.json()["code"] == "TOKEN_INVALIDO"

    vencido = _redefinir(client, _token_gravado(dados, "prof", "recuperacao", minutos=-1))
    assert vencido.status_code == 410
    assert vencido.json()["code"] == "TOKEN_EXPIRADO"

    usado = _redefinir(client, _token_gravado(dados, "prof", "recuperacao", usado=True))
    assert usado.status_code == 409


def test_token_de_verificacao_nao_serve_para_redefinir(client, dados):
    token = _token_gravado(dados, "prof", "verificacao")
    assert _redefinir(client, token).status_code == 404


def test_redefinir_recusa_senha_curta_sem_gastar_o_token(client, dados):
    token = _token_gravado(dados, "prof", "recuperacao")
    curta = _redefinir(client, token, "x" * (get_limits().senha_min_caracteres - 1))
    assert curta.status_code == 400
    assert curta.json()["code"] == "SENHA_CURTA"
    assert _login(client, f"prof{DOMINIO}", SENHA).status_code == 200
    assert _redefinir(client, token).status_code == 200
    _restaurar_senha(dados, "prof")


# ---------- Verificação de e-mail ----------


def _headers(dados, chave: str) -> dict[str, str]:
    slug, papel, _ = USUARIOS[chave]
    token = criar_access_token(dados[chave], dados[slug] if slug else None, papel)
    return {"Authorization": f"Bearer {token}", "X-Escola-Slug": slug or ""}


def _verificado(dados, chave: str) -> bool:
    (linha,) = _linhas("select email_verificado_em from usuarios where id = :u", u=dados[chave])
    return linha[0] is not None


def test_reenviar_e_verificar_email(client, dados, enviados):
    me = client.get("/auth/me", headers=_headers(dados, "novo"))
    assert me.json()["usuario"]["email_verificado"] is False

    primeiro = client.post("/auth/email/reenviar-verificacao", headers=_headers(dados, "novo"))
    assert primeiro.status_code == 200 and primeiro.json() == {"enviado": True}
    segundo = client.post("/auth/email/reenviar-verificacao", headers=_headers(dados, "novo"))
    assert segundo.status_code == 200
    assert all("/verificar-email/" in e.texto and "senha-a." in e.texto for e in enviados)
    antigo = _token_do_email(enviados[0], "/verificar-email")
    novo = _token_do_email(enviados[1], "/verificar-email")

    # Um token por vez: o link do primeiro e-mail já não vale
    assert client.post("/auth/email/verificar", json={"token": antigo}).status_code == 409
    assert not _verificado(dados, "novo")

    resposta = client.post("/auth/email/verificar", json={"token": novo})
    assert resposta.status_code == 200
    assert _verificado(dados, "novo")
    assert client.get("/auth/me", headers=_headers(dados, "novo")).json()["usuario"]["email_verificado"]

    # Uso único e, já verificado, não reenvia
    assert client.post("/auth/email/verificar", json={"token": novo}).status_code == 409
    ja = client.post("/auth/email/reenviar-verificacao", headers=_headers(dados, "novo"))
    assert ja.status_code == 409
    assert ja.json()["code"] == "EMAIL_JA_VERIFICADO"
    _executar("update usuarios set email_verificado_em = null where id = :u", u=dados["novo"])


def test_verificar_com_token_vencido_ou_inexistente(client, dados):
    vencido = _token_gravado(dados, "novo", "verificacao", minutos=-1)
    assert client.post("/auth/email/verificar", json={"token": vencido}).status_code == 410
    assert client.post("/auth/email/verificar", json={"token": "nao-existe-123456"}).status_code == 404
    recuperacao = _token_gravado(dados, "novo", "recuperacao")
    assert client.post("/auth/email/verificar", json={"token": recuperacao}).status_code == 404
    assert not _verificado(dados, "novo")


def test_reenviar_verificacao_exige_login_e_tem_limite(client, dados, enviados):
    assert client.post("/auth/email/reenviar-verificacao").status_code == 401
    limite = get_limits().pedidos_email_conta
    rota, headers = "/auth/email/reenviar-verificacao", _headers(dados, "novo")
    for _ in range(limite):
        assert client.post(rota, headers=headers).status_code == 200
    bloqueado = client.post(rota, headers=headers)
    assert bloqueado.status_code == 429
    assert len(enviados) == limite


def test_fila_fora_nao_derruba_o_reenvio(client, dados, monkeypatch):
    async def _fila_fora(_email) -> None:
        raise ConnectionError("redis fora")

    monkeypatch.setattr(auth_service, "agendar_email", _fila_fora)
    resposta = client.post("/auth/email/reenviar-verificacao", headers=_headers(dados, "novo"))
    assert resposta.status_code == 200
    assert resposta.json() == {"enviado": False}
    # O esqueci continua com a resposta genérica
    assert _esqueci(client, f"aluno{DOMINIO}").status_code == 202
