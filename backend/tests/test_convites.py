"""Aceitar convite e criar conta (UC-01, RF-01, RF-05, RN-01, RN-09, RN-14, RNF-04).

Precisa do Postgres e do Redis do docker compose:

    docker compose -f infra/docker-compose.yml up -d postgres redis migrate
    pytest
"""

from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
import redis
from apoio import banco_disponivel, novo_client, rodar
from sqlalchemy import text

from app.config import get_limits, get_settings
from app.core.security import gerar_token_opaco, hash_senha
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

DOMINIO = "@convite-test.br"
ESCOLAS = ("conv-a", "conv-b", "conv-s")  # conv-s fica suspensa
SENHA = "senha-forte-123"
SENHA_NOVA = "minha-senha-nova"


async def _limpar(s) -> None:
    await s.execute(text("delete from escolas where slug = any(:s)"), {"s": list(ESCOLAS)})
    await s.execute(text("delete from usuarios where email like :d"), {"d": f"%{DOMINIO}"})


@pytest.fixture(scope="module")
def dados() -> dict[str, UUID]:
    """Três escolas, um admin que convida e uma professora que já tem conta (é membro da conv-b)."""

    async def _seed() -> dict[str, UUID]:
        async with get_admin_sessionmaker()() as s:
            await _limpar(s)
            ids: dict[str, UUID] = {}
            for slug in ESCOLAS:
                ids[slug] = (
                    await s.execute(
                        text("insert into escolas (nome, slug, ativa) values (:n, :s, :a) returning id"),
                        {"n": f"Escola {slug}", "s": slug, "a": slug != "conv-s"},
                    )
                ).scalar_one()
            for chave in ("admin", "prof"):
                ids[chave] = (
                    await s.execute(
                        text(
                            "insert into usuarios (email, nome, senha_hash, termos_aceitos_em)"
                            " values (:e, :n, :h, now()) returning id"
                        ),
                        {"e": f"{chave}{DOMINIO}", "n": f"Nome {chave}", "h": hash_senha(SENHA)},
                    )
                ).scalar_one()
            await s.execute(
                text("insert into escola_membros values (:e, :u, 'professor')"),
                {"e": ids["conv-b"], "u": ids["prof"]},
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
def _zerar_tentativas():
    r = redis.Redis.from_url(get_settings().redis_url)
    chaves = list(r.scan_iter(f"tentativas:login:*{DOMINIO}:*"))
    if chaves:
        r.delete(*chaves)


def _convite(
    dados, slug: str, email: str, papel: str = "professor", dias: float = 7, aceito: bool = False
) -> str:
    """Grava um convite direto no banco e devolve o token (o que iria no e-mail)."""
    token, token_hash = gerar_token_opaco()

    async def _executar() -> None:
        async with get_admin_sessionmaker()() as s:
            await s.execute(
                text(
                    "insert into convites"
                    " (escola_id, email, papel, token_hash, criado_por, expira_em, aceito_em)"
                    " values (:e, :email, :p, :h, :c, :x, case when :a then now() end)"
                ),
                {
                    "e": dados[slug],
                    "email": email,
                    "p": papel,
                    "h": token_hash,
                    "c": dados["admin"],
                    "x": datetime.now(UTC) + timedelta(days=dias),
                    "a": aceito,
                },
            )
            await s.commit()

    rodar(_executar())
    return token


def _consultar(client, token: str, slug: str | None = "conv-a"):
    headers = {"X-Escola-Slug": slug} if slug else {}
    return client.post("/auth/convites/consultar", json={"token": token}, headers=headers)


def _aceitar(client, token: str, slug: str = "conv-a", **campos):
    corpo = {"token": token, "senha": SENHA_NOVA, "nome": "Ana Souza", "aceite_termos": True, **campos}
    return client.post("/auth/convites/aceitar", json=corpo, headers={"X-Escola-Slug": slug})


def _linha(sql: str, **params):
    async def _executar():
        async with get_admin_sessionmaker()() as s:
            return (await s.execute(text(sql), params)).mappings().first()

    return rodar(_executar())


def _vinculo(escola_id: UUID, usuario_id: UUID):
    return _linha(
        "select * from escola_membros where escola_id = :e and usuario_id = :u", e=escola_id, u=usuario_id
    )


# ---------- Conta nova ----------


def test_consulta_mostra_escola_email_e_papel(client, dados):
    token = _convite(dados, "conv-a", f"nova1{DOMINIO}")
    resposta = _consultar(client, token)
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["escola"]["slug"] == "conv-a"
    assert corpo["email"] == f"nova1{DOMINIO}"
    assert corpo["papel"] == "professor"
    assert corpo["conta_existente"] is False


def test_aceite_cria_conta_entra_na_escola_e_abre_sessao(client, dados):
    token = _convite(dados, "conv-a", f"nova2{DOMINIO}", papel="admin")
    resposta = _aceitar(client, token)
    assert resposta.status_code == 200, resposta.text
    sessao = resposta.json()["sessao"]
    assert sessao["papel"] == "admin"
    assert sessao["escola"]["slug"] == "conv-a"
    assert sessao["usuario"]["email"] == f"nova2{DOMINIO}"
    assert sessao["usuario"]["email_verificado"] is True  # RF-05: o link chegou no e-mail

    usuario = _linha("select * from usuarios where email = :e", e=f"nova2{DOMINIO}")
    assert usuario["nome"] == "Ana Souza"
    assert usuario["termos_aceitos_em"] is not None  # RNF-04
    vinculo = _vinculo(dados["conv-a"], usuario["id"])
    assert vinculo["papel"] == "admin" and vinculo["ativo"] is True

    # A conta nova entra pelo login normal
    login = client.post(
        "/auth/login",
        json={"email": f"nova2{DOMINIO}", "senha": SENHA_NOVA},
        headers={"X-Escola-Slug": "conv-a"},
    )
    assert login.status_code == 200
    assert login.json()["sessao"]["papel"] == "admin"


def test_convite_so_vale_uma_vez(client, dados):
    token = _convite(dados, "conv-a", f"nova3{DOMINIO}")
    assert _aceitar(client, token).status_code == 200
    resposta = _aceitar(client, token)
    assert resposta.status_code == 409
    assert resposta.json()["code"] == "CONVITE_JA_ACEITO"


@pytest.mark.parametrize(
    ("campos", "codigo"),
    [
        ({"nome": None}, "NOME_OBRIGATORIO"),
        ({"nome": " "}, "NOME_OBRIGATORIO"),
        ({"senha": "curta"}, "SENHA_CURTA"),
        ({"aceite_termos": False}, "TERMOS_NAO_ACEITOS"),
    ],
)
def test_conta_nova_exige_nome_senha_e_termo(client, dados, campos, codigo, request):
    # Um e-mail por caso (ex.: campos1-nome_obrigatorio): só cabe um convite em aberto por e-mail
    email = f"invalida-{request.node.callspec.id.lower()}{DOMINIO}"
    token = _convite(dados, "conv-a", email)
    resposta = _aceitar(client, token, **campos)
    assert resposta.status_code == 400
    assert resposta.json()["code"] == codigo
    assert _linha("select 1 from usuarios where email = :e", e=email) is None
    assert get_limits().senha_min_caracteres > len("curta")


# ---------- Convites que não valem ----------


def test_convite_vencido(client, dados):
    token = _convite(dados, "conv-a", f"vencido{DOMINIO}", dias=-1)
    for resposta in (_consultar(client, token), _aceitar(client, token)):
        assert resposta.status_code == 410
        assert resposta.json()["code"] == "CONVITE_EXPIRADO"


def test_token_desconhecido(client, dados):
    resposta = _consultar(client, "token-que-nao-existe-123")
    assert resposta.status_code == 404
    assert resposta.json()["code"] == "CONVITE_INVALIDO"


def test_convite_de_outra_escola_nao_aparece(client, dados):
    """RN-01: o link da conv-a aberto no subdomínio da conv-b não encontra nada (RLS)."""
    token = _convite(dados, "conv-a", f"outra{DOMINIO}")
    for resposta in (_consultar(client, token, slug="conv-b"), _aceitar(client, token, slug="conv-b")):
        assert resposta.status_code == 404
        assert resposta.json()["code"] == "CONVITE_INVALIDO"
    assert _linha("select 1 from usuarios where email = :e", e=f"outra{DOMINIO}") is None


def test_sem_subdominio_de_escola(client, dados):
    token = _convite(dados, "conv-a", f"semescola{DOMINIO}")
    assert _consultar(client, token, slug=None).status_code == 403


def test_escola_suspensa(client, dados):
    token = _convite(dados, "conv-s", f"suspensa{DOMINIO}")
    resposta = _aceitar(client, token, slug="conv-s")
    assert resposta.status_code == 403
    assert resposta.json()["code"] == "ESCOLA_SUSPENSA"


# ---------- Conta que já existe ----------


def test_conta_existente_confirma_com_a_senha_atual(client, dados):
    """A professora da conv-b é convidada para a conv-a: mesmo login, outro papel (RN-14)."""
    token = _convite(dados, "conv-a", f"prof{DOMINIO}", papel="aluno")
    assert _consultar(client, token).json()["conta_existente"] is True

    errada = _aceitar(client, token, senha="senha-errada-999", nome=None)
    assert errada.status_code == 401
    assert errada.json()["code"] == "CREDENCIAIS_INVALIDAS"

    certa = _aceitar(client, token, senha=SENHA, nome="Outro Nome")
    assert certa.status_code == 200, certa.text
    assert certa.json()["sessao"]["papel"] == "aluno"
    usuario = _linha("select * from usuarios where id = :u", u=dados["prof"])
    assert usuario["nome"] == "Nome prof"  # o nome enviado não troca o da conta
    assert usuario["email_verificado_em"] is not None
    # Continua professora na conv-b
    assert _vinculo(dados["conv-b"], dados["prof"])["papel"] == "professor"


def test_membro_ativo_nao_usa_convite(client, dados):
    token = _convite(dados, "conv-b", f"prof{DOMINIO}", papel="admin")
    resposta = _aceitar(client, token, slug="conv-b", senha=SENHA)
    assert resposta.status_code == 409
    assert resposta.json()["code"] == "JA_E_MEMBRO"


def test_membro_desativado_volta_com_o_papel_do_convite(client, dados):
    async def _desativar() -> None:
        async with get_admin_sessionmaker()() as s:
            await s.execute(
                text(
                    "insert into escola_membros (escola_id, usuario_id, papel, ativo)"
                    " values (:e, :u, 'aluno', false)"
                ),
                {"e": dados["conv-a"], "u": dados["admin"]},
            )
            await s.commit()

    rodar(_desativar())
    token = _convite(dados, "conv-a", f"admin{DOMINIO}", papel="professor")
    resposta = _aceitar(client, token, senha=SENHA)
    assert resposta.status_code == 200, resposta.text
    vinculo = _vinculo(dados["conv-a"], dados["admin"])
    assert vinculo["ativo"] is True and vinculo["papel"] == "professor"


def test_senha_errada_conta_no_limite_do_login(client, dados):
    """RNF-03: o aceite não vira atalho para adivinhar a senha de uma conta."""
    token = _convite(dados, "conv-a", f"prof{DOMINIO}", papel="professor")
    limite = get_limits().tentativas_login_por_minuto
    for _ in range(limite):
        assert _aceitar(client, token, senha="senha-errada-999").status_code == 401
    resposta = _aceitar(client, token, senha=SENHA)
    assert resposta.status_code == 429
    assert resposta.json()["code"] == "LOGIN_BLOQUEADO"
