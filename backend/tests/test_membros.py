"""Admin lista, desativa e reativa membros (UC-08, RF-16, RN-01, RN-14).

Precisa do Postgres e do Redis do docker compose (o login conta tentativas no Redis).
"""

from uuid import UUID

import pytest
import redis
from apoio import banco_disponivel, novo_client, rodar
from sqlalchemy import text

from app.config import get_settings
from app.core.ordenacao import COLLATION_PT_BR
from app.core.security import criar_access_token, hash_senha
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

DOMINIO = "@membros-test.br"
ESCOLAS = ("memb-a", "memb-b")
SENHA = "senha-forte-123"
# Usuário -> (escola, papel, ativo). "duplo" é aluno nas duas escolas.
MEMBROS = {
    "admin-a": ("memb-a", "admin", True),
    "admin2-a": ("memb-a", "admin", True),
    "prof-a": ("memb-a", "professor", True),
    "aluno-a": ("memb-a", "aluno", True),
    "saiu-a": ("memb-a", "aluno", False),
    "duplo": ("memb-a", "aluno", True),
    "admin-b": ("memb-b", "admin", True),
    "aluno-b": ("memb-b", "aluno", True),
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
            for chave, (slug, papel, ativo) in MEMBROS.items():
                ids[chave] = (
                    await s.execute(
                        text(
                            "insert into usuarios (email, nome, senha_hash)"
                            " values (:e, :n, :h) returning id"
                        ),
                        {"e": f"{chave}{DOMINIO}", "n": chave.capitalize(), "h": senha_hash},
                    )
                ).scalar_one()
                await s.execute(
                    text(
                        "insert into escola_membros (escola_id, usuario_id, papel, ativo)"
                        " values (:e, :u, :p, :a)"
                    ),
                    {"e": ids[slug], "u": ids[chave], "p": papel, "a": ativo},
                )
            await s.execute(
                text("insert into escola_membros (escola_id, usuario_id, papel) values (:e, :u, 'aluno')"),
                {"e": ids["memb-b"], "u": ids["duplo"]},
            )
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
    chaves = list(r.scan_iter(f"tentativas:login:*{DOMINIO}:*"))
    if chaves:
        r.delete(*chaves)


def _headers(dados, quem: str = "admin-a") -> dict[str, str]:
    slug, papel, _ = MEMBROS[quem]
    token = criar_access_token(dados[quem], dados[slug], papel)
    return {"Authorization": f"Bearer {token}", "X-Escola-Slug": slug}


def _listar(client, dados, quem: str = "admin-a", **filtros):
    return client.get("/escolas/membros", params=filtros, headers=_headers(dados, quem))


def _desativar(client, dados, alvo: str, quem: str = "admin-a"):
    return client.post(f"/escolas/membros/{dados[alvo]}/desativar", headers=_headers(dados, quem))


def _reativar(client, dados, alvo: str, quem: str = "admin-a"):
    return client.post(f"/escolas/membros/{dados[alvo]}/reativar", headers=_headers(dados, quem))


def _login(client, quem: str, slug: str):
    return client.post(
        "/auth/login",
        json={"email": f"{quem}{DOMINIO}", "senha": SENHA},
        headers={"X-Escola-Slug": slug},
    )


def _refresh(client, token: str, slug: str):
    return client.post("/auth/refresh", json={"refresh_token": token}, headers={"X-Escola-Slug": slug})


def _ativo(dados, quem: str) -> bool:
    slug = MEMBROS[quem][0]

    async def _executar() -> bool:
        async with get_admin_sessionmaker()() as s:
            return (
                await s.execute(
                    text("select ativo from escola_membros where escola_id = :e and usuario_id = :u"),
                    {"e": dados[slug], "u": dados[quem]},
                )
            ).scalar_one()

    return rodar(_executar())


def _definir_ativo(dados, quem: str, ativo: bool) -> None:
    slug = MEMBROS[quem][0]

    async def _executar() -> None:
        async with get_admin_sessionmaker()() as s:
            await s.execute(
                text("update escola_membros set ativo = :a where escola_id = :e and usuario_id = :u"),
                {"a": ativo, "e": dados[slug], "u": dados[quem]},
            )
            await s.commit()

    rodar(_executar())


# ---------- Listar ----------


def test_lista_os_membros_da_escola_por_nome(client, dados):
    resposta = _listar(client, dados)
    assert resposta.status_code == 200, resposta.text
    corpo = resposta.json()

    emails = [m["email"] for m in corpo]
    esperados = sorted(f"{k}{DOMINIO}" for k, (slug, _, _) in MEMBROS.items() if slug == "memb-a")
    assert sorted(emails) == esperados
    # Ordem da collation pt-BR (core/ordenacao.py), igual em qualquer Postgres
    assert [m["nome"] for m in corpo] == ["Admin-a", "Admin2-a", "Aluno-a", "Duplo", "Prof-a", "Saiu-a"]
    assert not any(e.startswith(("admin-b", "aluno-b")) for e in emails)  # RN-01
    saiu = next(m for m in corpo if m["email"] == f"saiu-a{DOMINIO}")
    assert saiu["usuario_id"] == str(dados["saiu-a"])
    assert saiu["papel"] == "aluno" and saiu["ativo"] is False and saiu["criado_em"]


def test_resumo_traz_so_contagens(client, dados):
    """Visão geral do admin numa chamada leve: números da própria escola, sem nome nem e-mail."""
    resposta = client.get("/escolas/resumo", headers=_headers(dados))
    assert resposta.status_code == 200, resposta.text
    # memb-a: admin-a, admin2-a, prof-a, aluno-a e duplo ativos ("saiu-a" está desativado)
    assert resposta.json() == {
        "membros_ativos": 5,
        "professores": 1,
        "alunos": 2,
        "convites_pendentes": 0,
        "disciplinas_ativas": 0,
    }
    assert DOMINIO not in resposta.text

    outra = client.get("/escolas/resumo", headers=_headers(dados, "admin-b")).json()
    assert outra["membros_ativos"] == 3 and outra["alunos"] == 2  # RN-01 ("duplo" é aluno nas duas)

    assert client.get("/escolas/resumo", headers=_headers(dados, "prof-a")).status_code == 403


def test_ordem_alfabetica_do_portugues():
    """Acento fica junto da letra base e maiúscula não muda a ordem, seja qual for a
    collation padrão do banco (a `C` poria "Ágata" depois de "Zeca")."""
    nomes = ["Zeca", "ana", "Ágata", "Álvaro", "Bruno", "Ana Clara"]

    async def _ordenar() -> list[str]:
        async with get_admin_sessionmaker()() as s:
            consulta = text(
                "select nome from unnest(cast(:nomes as text[])) as t(nome)"
                f' order by nome collate "{COLLATION_PT_BR}"'
            )
            return list((await s.execute(consulta, {"nomes": nomes})).scalars())

    assert rodar(_ordenar()) == ["Ágata", "Álvaro", "ana", "Ana Clara", "Bruno", "Zeca"]


def test_filtra_por_papel_e_por_situacao(client, dados):
    admins = _listar(client, dados, papel="admin").json()
    assert {m["papel"] for m in admins} == {"admin"} and len(admins) == 2

    inativos = _listar(client, dados, ativo="false").json()
    assert [m["email"] for m in inativos] == [f"saiu-a{DOMINIO}"]

    alunos_ativos = _listar(client, dados, papel="aluno", ativo="true").json()
    assert {m["email"] for m in alunos_ativos} == {f"aluno-a{DOMINIO}", f"duplo{DOMINIO}"}

    assert _listar(client, dados, papel="diretor").status_code == 422


def test_membro_com_vinculo_em_duas_escolas_aparece_com_o_papel_de_cada_uma(client, dados):
    # O admin da B vê só a B, mesmo o "duplo" tendo vínculo nas duas
    corpo = _listar(client, dados, "admin-b").json()
    assert {m["email"] for m in corpo} == {f"{n}{DOMINIO}" for n in ("admin-b", "aluno-b", "duplo")}


def test_professor_e_aluno_nao_gerenciam(client, dados):
    # Professor e aluno não têm "membro:ver" nem "membro:gerenciar"
    for quem in ("prof-a", "aluno-a"):
        for resposta in (
            _listar(client, dados, quem),
            _desativar(client, dados, "aluno-a", quem),
            _reativar(client, dados, "saiu-a", quem),
        ):
            assert resposta.status_code == 403
            assert resposta.json()["code"] == "SEM_PERMISSAO"
    assert _ativo(dados, "aluno-a") is True


# ---------- Desativar e reativar (RF-16) ----------


def test_membro_de_outra_escola_ou_inexistente_da_404(client, dados):
    for resposta in (
        _desativar(client, dados, "aluno-b"),
        _reativar(client, dados, "aluno-b"),
        client.post(
            "/escolas/membros/00000000-0000-0000-0000-000000000000/desativar", headers=_headers(dados)
        ),
    ):
        assert resposta.status_code == 404
        assert resposta.json()["code"] == "MEMBRO_NAO_ENCONTRADO"
    assert _ativo(dados, "aluno-b") is True


def test_admin_nao_desativa_a_si_mesmo(client, dados):
    resposta = _desativar(client, dados, "admin-a")
    assert resposta.status_code == 409
    assert resposta.json()["code"] == "NAO_PODE_DESATIVAR_A_SI_MESMO"
    assert _ativo(dados, "admin-a") is True


def test_nao_desativa_o_ultimo_admin_ativo(client, dados):
    # Com dois admins ativos, desativar um é permitido
    assert _desativar(client, dados, "admin2-a").status_code == 200
    _definir_ativo(dados, "admin2-a", True)
    # Admin desativado com o access token ainda válido: a rota aceita o papel do token, mas as
    # políticas do banco (migration 0006) leem o vínculo ativo e não deixam ele escrever. Assim
    # ele não consegue tirar o único admin ativo que sobrou (a trava some antes do ULTIMO_ADMIN).
    _definir_ativo(dados, "admin-a", False)
    try:
        resposta = _desativar(client, dados, "admin2-a", "admin-a")
        assert resposta.status_code == 404
        assert _ativo(dados, "admin2-a") is True
    finally:
        _definir_ativo(dados, "admin-a", True)


def test_desativado_nao_entra_e_reativar_devolve_o_acesso(client, dados):
    assert _login(client, "aluno-a", "memb-a").status_code == 200

    resposta = _desativar(client, dados, "aluno-a")
    assert resposta.status_code == 200, resposta.text
    assert resposta.json()["ativo"] is False and resposta.json()["papel"] == "aluno"

    assert _login(client, "aluno-a", "memb-a").status_code in (401, 403)

    resposta = _reativar(client, dados, "aluno-a")
    assert resposta.status_code == 200, resposta.text
    assert resposta.json()["ativo"] is True and resposta.json()["papel"] == "aluno"
    assert _login(client, "aluno-a", "memb-a").status_code == 200


def test_desativar_e_reativar_sao_idempotentes(client, dados):
    for _ in range(2):
        resposta = _desativar(client, dados, "prof-a")
        assert resposta.status_code == 200 and resposta.json()["ativo"] is False
    for _ in range(2):
        resposta = _reativar(client, dados, "prof-a")
        assert resposta.status_code == 200 and resposta.json()["ativo"] is True
    # Quem já saiu e é "último admin"/"si mesmo" não entra na regra; reativar quem já está ativo é 200
    assert _reativar(client, dados, "admin-a").json()["ativo"] is True
    assert _desativar(client, dados, "saiu-a").json()["ativo"] is False


def test_desativar_revoga_so_as_sessoes_da_escola(client, dados):
    token_a = _login(client, "duplo", "memb-a").json()["refresh_token"]
    token_b = _login(client, "duplo", "memb-b").json()["refresh_token"]

    assert _desativar(client, dados, "duplo").status_code == 200
    try:
        recusado = _refresh(client, token_a, "memb-a")
        assert recusado.status_code == 401
        mantido = _refresh(client, token_b, "memb-b")  # a escola B não foi afetada
        assert mantido.status_code == 200, mantido.text
    finally:
        _reativar(client, dados, "duplo")


def test_desativar_preserva_o_historico(client, dados):
    async def _contar() -> int:
        async with get_admin_sessionmaker()() as s:
            return (
                await s.execute(
                    text("select count(*) from escola_membros where escola_id = :e and usuario_id = :u"),
                    {"e": dados["memb-a"], "u": dados["aluno-a"]},
                )
            ).scalar_one()

    assert _desativar(client, dados, "aluno-a").status_code == 200
    try:
        assert rodar(_contar()) == 1  # o vínculo e tudo que aponta para ele continuam no banco
    finally:
        _reativar(client, dados, "aluno-a")
