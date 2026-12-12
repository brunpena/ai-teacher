"""Login, refresh, logout e /auth/me (UC-02, UC-05, RF-02, RF-03, RNF-01, RNF-03).

Precisa do Postgres e do Redis do docker compose:

    docker compose -f infra/docker-compose.yml up -d postgres redis migrate
    pytest
"""

from uuid import UUID

import pytest
import redis
from apoio import banco_disponivel, novo_client, rodar
from sqlalchemy import text

from app.config import get_limits, get_settings
from app.core.security import hash_senha
from app.database.session import get_admin_sessionmaker
from app.main import app


def _redis_disponivel() -> bool:
    try:
        return bool(redis.Redis.from_url(get_settings().redis_url).ping())
    except redis.RedisError:
        return False


pytestmark = pytest.mark.skipif(
    not (banco_disponivel() and _redis_disponivel()),
    reason="Postgres com a migration e Redis não disponíveis",
)

SENHA = "senha-forte-123"
ESCOLAS = ("auth-a", "auth-b", "auth-s")  # auth-s fica suspensa


@pytest.fixture(scope="module")
def dados() -> dict[str, UUID]:
    """Uma escola por slug, cada uma com um aluno; mais um superadmin e um membro desativado."""
    senha_hash = hash_senha(SENHA)

    async def _limpar(s) -> None:
        await s.execute(text("delete from escolas where slug = any(:s)"), {"s": list(ESCOLAS)})
        await s.execute(text("delete from usuarios where email like '%@auth-test.br'"))

    async def _usuario(s, email: str, superadmin: bool = False) -> UUID:
        return (
            await s.execute(
                text(
                    "insert into usuarios (email, nome, senha_hash, is_superadmin)"
                    " values (:e, 'Teste', :h, :sa) returning id"
                ),
                {"e": email, "h": senha_hash, "sa": superadmin},
            )
        ).scalar_one()

    async def _seed() -> dict[str, UUID]:
        async with get_admin_sessionmaker()() as s:
            await _limpar(s)
            ids: dict[str, UUID] = {}
            for slug in ESCOLAS:
                ids[slug] = (
                    await s.execute(
                        text("insert into escolas (nome, slug, ativa) values (:n, :s, :a) returning id"),
                        {"n": slug.upper(), "s": slug, "a": slug != "auth-s"},
                    )
                ).scalar_one()
                ids[f"aluno-{slug}"] = await _usuario(s, f"aluno-{slug}@auth-test.br")
                await s.execute(
                    text("insert into escola_membros values (:e, :u, 'aluno')"),
                    {"e": ids[slug], "u": ids[f"aluno-{slug}"]},
                )
            ids["desativado"] = await _usuario(s, "desativado@auth-test.br")
            await s.execute(
                text("insert into escola_membros (escola_id, usuario_id, papel, ativo) values (:e, :u, 'professor', false)"),
                {"e": ids["auth-a"], "u": ids["desativado"]},
            )
            ids["superadmin"] = await _usuario(s, "super@auth-test.br", superadmin=True)
            await s.commit()
            return ids

    async def _teardown() -> None:
        async with get_admin_sessionmaker()() as s:
            await _limpar(s)
            await s.commit()

    ids = rodar(_seed())
    yield ids
    rodar(_teardown())


@pytest.fixture(scope="module")
def client():
    with novo_client(app) as c:
        yield c


@pytest.fixture(autouse=True)
def _zerar_tentativas():
    r = redis.Redis.from_url(get_settings().redis_url)
    chaves = list(r.scan_iter("tentativas:login:*@auth-test.br:*"))
    if chaves:
        r.delete(*chaves)


def _login(client, email: str, slug: str | None = "auth-a", senha: str = SENHA):
    headers = {"X-Escola-Slug": slug} if slug else {}
    return client.post("/auth/login", json={"email": email, "senha": senha}, headers=headers)


def _definir_membro_ativo(escola_id: UUID, usuario_id: UUID, ativo: bool) -> None:
    async def _executar() -> None:
        async with get_admin_sessionmaker()() as s:
            await s.execute(
                text("update escola_membros set ativo = :a where escola_id = :e and usuario_id = :u"),
                {"a": ativo, "e": escola_id, "u": usuario_id},
            )
            await s.commit()

    rodar(_executar())


# ---------- Login ----------


def test_login_do_aluno_abre_sessao_na_escola(client, dados):
    resposta = _login(client, "Aluno-Auth-A@auth-test.br")  # e-mail sem diferenciar maiúsculas
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["sessao"]["papel"] == "aluno"
    assert corpo["sessao"]["escola"]["slug"] == "auth-a"
    assert corpo["access_token"] and corpo["refresh_token"]

    me = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {corpo['access_token']}", "X-Escola-Slug": "auth-a"},
    )
    assert me.status_code == 200
    assert me.json()["usuario"]["email"] == "aluno-auth-a@auth-test.br"


@pytest.mark.parametrize(
    ("email", "senha", "slug"),
    [
        ("aluno-auth-a@auth-test.br", "senha-errada", "auth-a"),  # senha errada
        ("ninguem@auth-test.br", SENHA, "auth-a"),  # conta não existe
        ("aluno-auth-b@auth-test.br", SENHA, "auth-a"),  # conta existe, mas não é membro
        ("desativado@auth-test.br", SENHA, "auth-a"),  # membro desativado (RF-16)
        ("aluno-auth-a@auth-test.br", SENHA, None),  # sem escola e não é superadmin
    ],
)
def test_falhas_de_login_tem_a_mesma_mensagem(client, dados, email, senha, slug):
    resposta = _login(client, email, slug, senha)
    assert resposta.status_code == 401
    assert resposta.json() == {"code": "CREDENCIAIS_INVALIDAS", "message": "E-mail ou senha incorretos."}


def test_superadmin_entra_sem_escola(client, dados):
    resposta = _login(client, "super@auth-test.br", slug=None)
    assert resposta.status_code == 200
    sessao = resposta.json()["sessao"]
    assert sessao["is_superadmin"] is True
    assert sessao["escola"] is None and sessao["papel"] is None


def test_escola_suspensa_avisa_o_membro(client, dados):
    resposta = _login(client, "aluno-auth-s@auth-test.br", "auth-s")
    assert resposta.status_code == 403
    assert resposta.json()["code"] == "ESCOLA_SUSPENSA"


def test_escola_inexistente(client, dados):
    assert _login(client, "aluno-auth-a@auth-test.br", "nao-existe").status_code == 404


def test_bloqueio_apos_tentativas_erradas(client, dados):
    """RNF-03: 5 tentativas erradas por minuto bloqueiam aquele e-mail e IP."""
    limite = get_limits().tentativas_login_por_minuto
    for _ in range(limite):
        assert _login(client, "aluno-auth-a@auth-test.br", senha="errada").status_code == 401

    bloqueado = _login(client, "aluno-auth-a@auth-test.br")  # mesmo com a senha certa
    assert bloqueado.status_code == 429
    assert bloqueado.json()["code"] == "LOGIN_BLOQUEADO"

    # Outro e-mail do mesmo IP continua entrando
    assert _login(client, "super@auth-test.br", slug=None).status_code == 200


# ---------- Refresh e logout ----------


def _refresh(client, token: str, slug: str | None = "auth-a"):
    headers = {"X-Escola-Slug": slug} if slug else {}
    return client.post("/auth/refresh", json={"refresh_token": token}, headers=headers)


def test_refresh_troca_o_par_e_recusa_o_token_antigo(client, dados):
    antigo = _login(client, "aluno-auth-a@auth-test.br").json()["refresh_token"]

    novo = _refresh(client, antigo)
    assert novo.status_code == 200
    novo_token = novo.json()["refresh_token"]
    assert novo_token != antigo
    assert novo.json()["sessao"]["papel"] == "aluno"

    # O antigo não vale mais; reapareceu dentro da tolerância, então o novo segue válido
    repetido = _refresh(client, antigo)
    assert repetido.status_code == 401
    assert repetido.json()["code"] == "SESSAO_JA_RENOVADA"
    assert _refresh(client, novo_token).status_code == 200


def test_reuso_de_token_antigo_derruba_todas_as_sessoes(client, dados, monkeypatch):
    monkeypatch.setattr(get_limits(), "refresh_reuso_tolerancia_segundos", 0)
    antigo = _login(client, "aluno-auth-a@auth-test.br").json()["refresh_token"]
    atual = _refresh(client, antigo).json()["refresh_token"]

    roubo = _refresh(client, antigo)
    assert roubo.status_code == 401
    assert roubo.json()["code"] == "SESSAO_INVALIDA"
    assert _refresh(client, atual).status_code == 401  # todas as sessões revogadas


def test_refresh_de_outra_escola_e_recusado(client, dados):
    token = _login(client, "aluno-auth-a@auth-test.br").json()["refresh_token"]
    resposta = _refresh(client, token, slug="auth-b")
    assert resposta.status_code == 401
    assert resposta.json()["code"] == "ESCOLA_DIFERENTE"


def test_membro_desativado_perde_a_sessao_no_refresh(client, dados):
    token = _login(client, "aluno-auth-b@auth-test.br", "auth-b").json()["refresh_token"]
    _definir_membro_ativo(dados["auth-b"], dados["aluno-auth-b"], False)
    try:
        resposta = _refresh(client, token, slug="auth-b")
        assert resposta.status_code == 401
        assert resposta.json()["code"] == "ACESSO_ENCERRADO"
    finally:
        _definir_membro_ativo(dados["auth-b"], dados["aluno-auth-b"], True)


def test_logout_encerra_a_sessao(client, dados):
    token = _login(client, "aluno-auth-a@auth-test.br").json()["refresh_token"]
    assert client.post("/auth/logout", json={"refresh_token": token}).status_code == 204
    assert _refresh(client, token).status_code == 401


def test_me_sem_token(client):
    assert client.get("/auth/me").status_code == 401
