"""Exclusão da própria conta (RNF-05, LGPD).

Precisa do Postgres e do Redis do docker compose (o limite de tentativas usa o Redis).
O e-mail de confirmação é interceptado, não vai para a fila.
"""

from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
import redis
from apoio import banco_disponivel, novo_client, rodar
from sqlalchemy import text

from app.config import get_limits, get_settings
from app.core import email as modulo_email
from app.core.security import criar_access_token, hash_senha, verificar_senha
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

DOMINIO = "@excluir-test.br"
ESCOLAS = ("exc-a", "exc-b")
SENHA = "senha-forte-123"
# Usuário -> vínculos [(escola, papel)]
MEMBROS = {
    "aluno": [("exc-a", "aluno"), ("exc-b", "aluno")],
    "colega": [("exc-a", "aluno")],
    "admin-unico": [("exc-a", "admin")],
    "admin1-b": [("exc-b", "admin")],
    "admin2-b": [("exc-b", "admin")],
    "prof": [("exc-a", "professor")],
    "super": [],
}


def _email(chave: str) -> str:
    return f"{chave}{DOMINIO}"


@pytest.fixture
def dados() -> dict[str, UUID]:
    """Recriado a cada teste: a exclusão muda os dados."""

    async def _seed() -> dict[str, UUID]:
        senha_hash = hash_senha(SENHA)
        agora = datetime.now(UTC)
        async with get_admin_sessionmaker()() as s:
            await s.execute(text("delete from escolas where slug = any(:s)"), {"s": list(ESCOLAS)})
            await s.execute(text("delete from usuarios where email like :d"), {"d": f"%{DOMINIO}"})
            ids: dict[str, UUID] = {}
            for slug in ESCOLAS:
                ids[slug] = (
                    await s.execute(
                        text("insert into escolas (nome, slug) values (:n, :s) returning id"),
                        {"n": f"Escola {slug}", "s": slug},
                    )
                ).scalar_one()
            for chave, vinculos in MEMBROS.items():
                ids[chave] = (
                    await s.execute(
                        text(
                            "insert into usuarios (email, nome, senha_hash, is_superadmin, email_verificado_em,"
                            " termos_aceitos_em) values (:e, :n, :h, :sa, now(), now()) returning id"
                        ),
                        {"e": _email(chave), "n": f"Nome {chave}", "h": senha_hash, "sa": chave == "super"},
                    )
                ).scalar_one()
                for slug, papel in vinculos:
                    await s.execute(
                        text("insert into escola_membros (escola_id, usuario_id, papel) values (:e, :u, :p)"),
                        {"e": ids[slug], "u": ids[chave], "p": papel},
                    )

            # Disciplinas criadas pelo professor e pelo admin (criado_por aponta para eles)
            for slug, criador, codigo in (("exc-a", "prof", "EX-A"), ("exc-b", "admin1-b", "EX-B")):
                ids[f"disc-{slug}"] = (
                    await s.execute(
                        text(
                            "insert into disciplinas (escola_id, nome, codigo_acesso, criado_por)"
                            " values (:e, :n, :c, :u) returning id"
                        ),
                        {"e": ids[slug], "n": f"EXC {slug}", "c": codigo, "u": ids[criador]},
                    )
                ).scalar_one()
            await s.execute(
                text("insert into disciplina_professores (disciplina_id, usuario_id, escola_id) values (:d, :u, :e)"),
                {"d": ids["disc-exc-a"], "u": ids["prof"], "e": ids["exc-a"]},
            )
            for slug, quem in (("exc-a", "aluno"), ("exc-b", "aluno"), ("exc-a", "colega")):
                await s.execute(
                    text("insert into matriculas (disciplina_id, usuario_id, escola_id) values (:d, :u, :e)"),
                    {"d": ids[f"disc-{slug}"], "u": ids[quem], "e": ids[slug]},
                )
                conversa = (
                    await s.execute(
                        text(
                            "insert into conversas (escola_id, disciplina_id, aluno_id) values (:e, :d, :u)"
                            " returning id"
                        ),
                        {"e": ids[slug], "d": ids[f"disc-{slug}"], "u": ids[quem]},
                    )
                ).scalar_one()
                for autor in ("aluno", "tutor"):
                    await s.execute(
                        text("insert into mensagens (escola_id, conversa_id, autor, conteudo) values (:e, :c, :a, 'x')"),
                        {"e": ids[slug], "c": conversa, "a": autor},
                    )

            # Sessão, token de e-mail e um convite pendente para o e-mail do aluno
            await s.execute(
                text("insert into sessoes (usuario_id, escola_id, token_hash, expira_em) values (:u, :e, :t, :x)"),
                {"u": ids["aluno"], "e": ids["exc-a"], "t": f"hash-{ids['aluno']}", "x": agora + timedelta(days=1)},
            )
            await s.execute(
                text(
                    "insert into tokens_email (usuario_id, tipo, token_hash, expira_em)"
                    " values (:u, 'recuperacao', :t, :x)"
                ),
                {"u": ids["aluno"], "t": f"email-{ids['aluno']}", "x": agora + timedelta(hours=1)},
            )
            await s.execute(
                text(
                    "insert into convites (escola_id, email, papel, token_hash, criado_por, expira_em)"
                    " values (:e, :email, 'aluno', :t, :u, :x)"
                ),
                {
                    "e": ids["exc-b"],
                    "email": _email("aluno"),
                    "t": f"convite-{ids['aluno']}",
                    "u": ids["admin1-b"],
                    "x": agora + timedelta(days=7),
                },
            )
            await s.commit()
            return ids

    async def _teardown() -> None:
        async with get_admin_sessionmaker()() as s:
            await s.execute(text("delete from escolas where slug = any(:s)"), {"s": list(ESCOLAS)})
            await s.execute(text("delete from usuarios where email like :d"), {"d": f"%{DOMINIO}"})
            await s.execute(
                text("delete from usuarios where id = any(:ids)"),
                {"ids": [v for k, v in ids.items() if k in MEMBROS]},
            )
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
    chaves = [c for c in r.scan_iter("tentativas:login:*") if DOMINIO in c.decode()]
    if chaves:
        r.delete(*chaves)


@pytest.fixture(autouse=True)
def emails(monkeypatch) -> list[modulo_email.Email]:
    enviados: list[modulo_email.Email] = []

    async def _agendar(email: modulo_email.Email) -> None:
        enviados.append(email)

    monkeypatch.setattr(auth_service, "agendar_email", _agendar)
    return enviados


def _h(dados, quem: str) -> dict[str, str]:
    if quem == "super":
        token = criar_access_token(dados[quem], None, None, is_superadmin=True)
        return {"Authorization": f"Bearer {token}"}
    slug, papel = MEMBROS[quem][0]
    return {"Authorization": f"Bearer {criar_access_token(dados[quem], dados[slug], papel)}", "X-Escola-Slug": slug}


def _excluir(client, dados, quem: str, senha: str = SENHA):
    return client.post("/auth/conta/excluir", json={"senha": senha}, headers=_h(dados, quem))


def _contar(sql: str, **params) -> int:
    async def _executar() -> int:
        async with get_admin_sessionmaker()() as s:
            return (await s.execute(text(sql), params)).scalar_one()

    return rodar(_executar())


def _usuario(usuario_id: UUID):
    async def _executar():
        async with get_admin_sessionmaker()() as s:
            return (await s.execute(text("select * from usuarios where id = :u"), {"u": usuario_id})).mappings().one()

    return rodar(_executar())


# ---------- Caminho feliz ----------


def test_aluno_exclui_a_conta_em_todas_as_escolas(client, dados, emails):
    aluno = dados["aluno"]
    assert _contar("select count(*) from conversas where aluno_id = :u", u=aluno) == 2

    resposta = _excluir(client, dados, "aluno")
    assert resposta.status_code == 200, resposta.text
    assert resposta.json()["mensagem"] == "Sua conta foi excluída."

    # Conversas (e mensagens) das duas escolas somem
    assert _contar("select count(*) from conversas where aluno_id = :u", u=aluno) == 0
    assert (
        _contar(
            "select count(*) from mensagens m join conversas c on c.id = m.conversa_id"
            " where c.disciplina_id = any(:d) and c.aluno_id = :u",
            d=[dados["disc-exc-a"], dados["disc-exc-b"]],
            u=aluno,
        )
        == 0
    )
    for tabela in ("matriculas", "escola_membros", "sessoes", "tokens_email"):
        assert _contar(f"select count(*) from {tabela} where usuario_id = :u", u=aluno) == 0, tabela
    assert _contar("select count(*) from convites where email = :e", e=_email("aluno")) == 0

    # A linha fica, anonimizada
    usuario = _usuario(aluno)
    assert usuario["nome"] == "Conta excluída"
    assert usuario["email"] == f"excluido-{aluno}@invalido"
    assert usuario["ativo"] is False
    assert usuario["email_verificado_em"] is None
    assert usuario["termos_aceitos_em"] is None
    assert not verificar_senha(SENHA, usuario["senha_hash"])

    # Os dados de outro aluno continuam
    assert _contar("select count(*) from conversas where aluno_id = :u", u=dados["colega"]) == 1
    assert _contar("select count(*) from matriculas where usuario_id = :u", u=dados["colega"]) == 1

    # Confirmação no endereço original, sem dados das conversas
    assert len(emails) == 1
    assert emails[0].para == _email("aluno")
    assert "excluída" in emails[0].assunto


def test_depois_de_excluir_nao_entra_mais(client, dados):
    assert _excluir(client, dados, "aluno").status_code == 200
    login = client.post(
        "/auth/login", json={"email": _email("aluno"), "senha": SENHA}, headers={"X-Escola-Slug": "exc-a"}
    )
    assert login.status_code == 401
    # O e-mail original fica livre (não existe mais conta com ele)
    assert _contar("select count(*) from usuarios where email = :e", e=_email("aluno")) == 0
    # Pedir de novo com o token antigo: a conta não está mais ativa
    assert _excluir(client, dados, "aluno").status_code == 401


def test_professor_que_criou_disciplina_pode_excluir(client, dados):
    resposta = _excluir(client, dados, "prof")
    assert resposta.status_code == 200, resposta.text
    # A disciplina continua, apontando para a conta anonimizada
    assert _contar("select count(*) from disciplinas where id = :d and criado_por = :u",
                   d=dados["disc-exc-a"], u=dados["prof"]) == 1
    assert _contar("select count(*) from disciplina_professores where usuario_id = :u", u=dados["prof"]) == 0
    assert _usuario(dados["prof"])["nome"] == "Conta excluída"


def test_admin_com_outro_admin_pode_excluir(client, dados):
    resposta = _excluir(client, dados, "admin1-b")
    assert resposta.status_code == 200, resposta.text
    # O convite que ele criou continua (criado_por aponta para a conta anonimizada)
    assert _contar("select count(*) from convites where criado_por = :u", u=dados["admin1-b"]) == 1
    assert _contar(
        "select count(*) from escola_membros where escola_id = :e and papel = 'admin' and ativo",
        e=dados["exc-b"],
    ) == 1


# ---------- Recusas ----------


def test_senha_errada_nao_exclui(client, dados, emails):
    resposta = _excluir(client, dados, "aluno", senha="senha-errada")
    assert resposta.status_code == 403
    assert resposta.json()["code"] == "SENHA_INCORRETA"
    assert _usuario(dados["aluno"])["email"] == _email("aluno")
    assert _contar("select count(*) from conversas where aluno_id = :u", u=dados["aluno"]) == 2
    assert emails == []


def test_tentativas_de_senha_sao_limitadas(client, dados):
    limite = get_limits().tentativas_login_por_minuto
    for _ in range(limite):
        assert _excluir(client, dados, "aluno", senha="senha-errada").status_code == 403
    resposta = _excluir(client, dados, "aluno")  # mesmo com a senha certa
    assert resposta.status_code == 429
    assert resposta.json()["code"] == "LOGIN_BLOQUEADO"
    assert _usuario(dados["aluno"])["ativo"] is True


def test_ultimo_admin_nao_pode_excluir(client, dados, emails):
    resposta = _excluir(client, dados, "admin-unico")
    assert resposta.status_code == 409
    assert resposta.json()["code"] == "ULTIMO_ADMIN"
    assert _usuario(dados["admin-unico"])["ativo"] is True
    assert _contar("select count(*) from escola_membros where usuario_id = :u", u=dados["admin-unico"]) == 1
    assert emails == []


def test_ultimo_admin_depois_que_o_outro_saiu(client, dados):
    assert _excluir(client, dados, "admin1-b").status_code == 200
    resposta = _excluir(client, dados, "admin2-b")
    assert resposta.status_code == 409
    assert resposta.json()["code"] == "ULTIMO_ADMIN"


def test_superadmin_nao_pode_excluir_por_aqui(client, dados):
    resposta = _excluir(client, dados, "super")
    assert resposta.status_code == 403
    assert resposta.json()["code"] == "SUPERADMIN_NAO_PODE_EXCLUIR"
    assert _usuario(dados["super"])["ativo"] is True


def test_sem_login(client):
    resposta = client.post("/auth/conta/excluir", json={"senha": SENHA})
    assert resposta.status_code == 401
