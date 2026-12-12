"""Superadmin cadastra escola e convida o primeiro admin (UC-06, RF-10, RN-09).

Precisa do Postgres do docker compose (o e-mail é interceptado, não vai para a fila):

    docker compose -f infra/docker-compose.yml up -d postgres redis migrate
    pytest
"""

import re
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from uuid import UUID

import pytest
from apoio import banco_disponivel, novo_client, rodar
from sqlalchemy import text

from app.config import get_limits
from app.core import email as modulo_email
from app.core.security import criar_access_token, hash_senha, hash_token
from app.database.session import get_admin_sessionmaker
from app.main import app
from app.modules.escolas import service as escolas_service

pytestmark = pytest.mark.skipif(not banco_disponivel(), reason="Postgres com a migration não disponível")

PREFIXO = "sat-"  # slugs das escolas criadas aqui
DOMINIO = "@superadmin-test.br"


async def _limpar(s) -> None:
    await s.execute(text("delete from escolas where slug like :p"), {"p": f"{PREFIXO}%"})
    await s.execute(text("delete from usuarios where email like :d"), {"d": f"%{DOMINIO}"})


@pytest.fixture(scope="module")
def dados() -> dict[str, UUID]:
    """Um superadmin e um admin comum (de uma escola), para conferir quem pode usar as rotas."""

    async def _seed() -> dict[str, UUID]:
        async with get_admin_sessionmaker()() as s:
            await _limpar(s)
            ids: dict[str, UUID] = {}
            for chave, superadmin in (("super", True), ("admin", False)):
                ids[chave] = (
                    await s.execute(
                        text(
                            "insert into usuarios (email, nome, senha_hash, is_superadmin)"
                            " values (:e, 'Teste', :h, :sa) returning id"
                        ),
                        {"e": f"{chave}{DOMINIO}", "h": hash_senha("senha-forte-123"), "sa": superadmin},
                    )
                ).scalar_one()
            ids["escola"] = (
                await s.execute(
                    text("insert into escolas (nome, slug) values ('Escola base', :s) returning id"),
                    {"s": f"{PREFIXO}base"},
                )
            ).scalar_one()
            await s.execute(
                text("insert into escola_membros values (:e, :u, 'admin')"),
                {"e": ids["escola"], "u": ids["admin"]},
            )
            await s.commit()
            return ids

    async def _teardown() -> None:
        async with get_admin_sessionmaker()() as s:
            await _limpar(s)
            await s.commit()

    yield rodar(_seed())
    rodar(_teardown())


@pytest.fixture(scope="module")
def client():
    with novo_client(app) as c:
        yield c


@pytest.fixture(autouse=True)
def emails(monkeypatch) -> list[modulo_email.Email]:
    """Guarda os e-mails que o service mandaria para a fila."""
    enviados: list[modulo_email.Email] = []

    async def _agendar(email: modulo_email.Email) -> None:
        enviados.append(email)

    monkeypatch.setattr(escolas_service, "agendar_email", _agendar)
    return enviados


def _headers_super(dados) -> dict[str, str]:
    return {"Authorization": f"Bearer {criar_access_token(dados['super'], None, None, is_superadmin=True)}"}


def _cadastrar(client, dados, slug: str, email: str = f"diretora{DOMINIO}", nome: str = "Escola Teste"):
    return client.post(
        "/superadmin/escolas",
        json={"nome": nome, "slug": slug, "email_admin": email},
        headers=_headers_super(dados),
    )


def _consultar(sql: str, **params):
    async def _executar():
        async with get_admin_sessionmaker()() as s:
            return (await s.execute(text(sql), params)).mappings().all()

    return rodar(_executar())


# ---------- Acesso ----------


def test_sem_login_recebe_401(client, dados):
    assert client.get("/superadmin/escolas").status_code == 401


def test_admin_de_escola_nao_e_superadmin(client, dados):
    token = criar_access_token(dados["admin"], dados["escola"], "admin")
    resposta = client.get(
        "/superadmin/escolas",
        headers={"Authorization": f"Bearer {token}", "X-Escola-Slug": f"{PREFIXO}base"},
    )
    assert resposta.status_code == 403
    assert resposta.json()["code"] == "SOMENTE_SUPERADMIN"


# ---------- Cadastro (UC-06) ----------


def test_cadastra_escola_e_convida_o_primeiro_admin(client, dados, emails):
    resposta = _cadastrar(client, dados, f"  {PREFIXO.upper()}NOVA ", email=f"  Diretora{DOMINIO} ")
    assert resposta.status_code == 201, resposta.text
    corpo = resposta.json()
    assert corpo["escola"]["slug"] == f"{PREFIXO}nova"
    assert corpo["convite"]["email"] == f"diretora{DOMINIO}"
    assert corpo["convite"]["papel"] == "admin"
    assert corpo["convite_enviado"] is True
    assert "token" not in corpo["convite"]

    validade = timedelta(days=get_limits().validade_convite_dias)
    expira_em = datetime.fromisoformat(corpo["convite"]["expira_em"])
    assert abs(expira_em - (datetime.now(UTC) + validade)) < timedelta(minutes=1)

    escola = _consultar("select * from escolas where slug = :s", s=f"{PREFIXO}nova")[0]
    assert escola["ativa"] is True
    assert escola["limite_msgs_aluno_dia"] == get_limits().msgs_por_aluno_dia
    convite = _consultar("select * from convites where escola_id = :e", e=escola["id"])
    assert len(convite) == 1
    assert convite[0]["criado_por"] == dados["super"]
    assert convite[0]["aceito_em"] is None

    # O e-mail leva o link no subdomínio da escola; o banco só guarda o hash do token
    assert len(emails) == 1
    assert emails[0].para == f"diretora{DOMINIO}"
    link = re.search(r"https?://\S+/convite/(\S+)", emails[0].texto)
    assert link and f"//{PREFIXO}nova." in link.group(0)
    assert hash_token(link.group(1)) == convite[0]["token_hash"]
    assert link.group(1) not in convite[0]["token_hash"]


def test_slug_em_uso_e_recusado(client, dados, emails):
    assert _cadastrar(client, dados, f"{PREFIXO}dupla").status_code == 201
    resposta = _cadastrar(client, dados, f"{PREFIXO}dupla", nome="Outra")
    assert resposta.status_code == 409
    assert resposta.json()["code"] == "SLUG_EM_USO"
    assert len(emails) == 1  # só o convite da primeira


def test_slug_reservado_e_recusado(client, dados, emails):
    resposta = _cadastrar(client, dados, "admin")
    assert resposta.status_code == 409
    assert resposta.json()["code"] == "SLUG_RESERVADO"
    assert emails == []


@pytest.mark.parametrize(
    "campos",
    [
        {"slug": "escola nova!"},
        {"slug": "x"},
        {"email_admin": "sem-arroba"},
        {"nome": " "},
    ],
)
def test_dados_invalidos_retornam_422(client, dados, campos):
    corpo = {"nome": "Escola", "slug": f"{PREFIXO}valida", "email_admin": f"a{DOMINIO}", **campos}
    resposta = client.post("/superadmin/escolas", json=corpo, headers=_headers_super(dados))
    assert resposta.status_code == 422


def test_falha_na_fila_nao_desfaz_a_escola(client, dados, monkeypatch):
    async def _fila_fora(_email) -> None:
        raise ConnectionError("Redis fora do ar")

    monkeypatch.setattr(escolas_service, "agendar_email", _fila_fora)
    resposta = _cadastrar(client, dados, f"{PREFIXO}semfila")
    assert resposta.status_code == 201
    assert resposta.json()["convite_enviado"] is False
    assert _consultar("select 1 from escolas where slug = :s", s=f"{PREFIXO}semfila")


# ---------- Lista ----------


def test_lista_mostra_se_o_primeiro_admin_ja_entrou(client, dados):
    _cadastrar(client, dados, f"{PREFIXO}lista")
    resposta = client.get("/superadmin/escolas", headers=_headers_super(dados))
    assert resposta.status_code == 200
    por_slug = {e["slug"]: e for e in resposta.json()}

    assert por_slug[f"{PREFIXO}lista"]["admins"] == 0
    assert por_slug[f"{PREFIXO}lista"]["convites_admin_pendentes"] == 1
    assert por_slug[f"{PREFIXO}base"]["admins"] == 1
    assert por_slug[f"{PREFIXO}base"]["convites_admin_pendentes"] == 0


# ---------- Link do e-mail ----------


def test_link_da_escola_usa_o_subdominio(monkeypatch):
    monkeypatch.setattr(modulo_email, "get_settings", lambda: SimpleNamespace(frontend_url="https://aivo.app"))
    assert modulo_email.link_da_escola("utfpr", "/convite/abc") == "https://utfpr.aivo.app/convite/abc"
