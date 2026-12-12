"""Convites do admin: convidar, listar e reenviar (UC-08, RF-11, RF-12, RN-01, RN-09, RN-14).

Precisa do Postgres do docker compose com as migrations aplicadas:

    docker compose -f infra/docker-compose.yml up -d postgres migrate
    pytest
"""

import re
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from apoio import banco_disponivel, novo_client, rodar
from sqlalchemy import text

from app.config import get_limits
from app.core import email as modulo_email
from app.core.security import criar_access_token, gerar_token_opaco
from app.database.session import get_admin_sessionmaker
from app.main import app
from app.modules.escolas import service as escolas_service

pytestmark = pytest.mark.skipif(not banco_disponivel(), reason="banco com a migration não disponível")

DOMINIO = "@conv-admin-test.br"
ESCOLAS = ("cadm-a", "cadm-b")
# Usuário -> (escola, papel, ativo)
MEMBROS = {
    "admin-a": ("cadm-a", "admin", True),
    "admin-b": ("cadm-b", "admin", True),
    "prof-a": ("cadm-a", "professor", True),
    "aluno-a": ("cadm-a", "aluno", True),
    "saiu-a": ("cadm-a", "aluno", False),
}


async def _limpar(s) -> None:
    await s.execute(text("delete from escolas where slug = any(:s)"), {"s": list(ESCOLAS)})
    await s.execute(text("delete from usuarios where email like :d"), {"d": f"%{DOMINIO}"})


@pytest.fixture(scope="module")
def dados() -> dict[str, UUID]:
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
                            " values (:e, :n, 'x') returning id"
                        ),
                        {"e": f"{chave}{DOMINIO}", "n": chave},
                    )
                ).scalar_one()
                await s.execute(
                    text(
                        "insert into escola_membros (escola_id, usuario_id, papel, ativo)"
                        " values (:e, :u, :p, :a)"
                    ),
                    {"e": ids[slug], "u": ids[chave], "p": papel, "a": ativo},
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


def _headers(dados, quem: str = "admin-a") -> dict[str, str]:
    slug, papel, _ = MEMBROS[quem]
    token = criar_access_token(dados[quem], dados[slug], papel)
    return {"Authorization": f"Bearer {token}", "X-Escola-Slug": slug}


def _convidar(client, dados, emails: list[str], papel: str = "professor", quem: str = "admin-a"):
    corpo = {"emails": emails, "papel": papel}
    return client.post("/escolas/convites", json=corpo, headers=_headers(dados, quem))


def _token_do_email(email: modulo_email.Email) -> str:
    return re.search(r"/convite/(\S+)", email.texto).group(1)


def _consultar_convite(client, token: str, slug: str = "cadm-a"):
    return client.post("/auth/convites/consultar", json={"token": token}, headers={"X-Escola-Slug": slug})


def _linhas(sql: str, **params):
    async def _executar():
        async with get_admin_sessionmaker()() as s:
            return (await s.execute(text(sql), params)).mappings().all()

    return rodar(_executar())


def _inserir_convite(dados, slug: str, email: str, dias: float, aceito: bool = False) -> UUID:
    _, token_hash = gerar_token_opaco()

    async def _executar() -> UUID:
        async with get_admin_sessionmaker()() as s:
            convite_id = (
                await s.execute(
                    text(
                        "insert into convites"
                        " (escola_id, email, papel, token_hash, criado_por, expira_em, aceito_em)"
                        " values (:e, :email, 'aluno', :h, :c, :x, case when :a then now() end) returning id"
                    ),
                    {
                        "e": dados[slug],
                        "email": email,
                        "h": token_hash,
                        "c": dados[f"admin-{slug[-1]}"],
                        "x": datetime.now(UTC) + timedelta(days=dias),
                        "a": aceito,
                    },
                )
            ).scalar_one()
            await s.commit()
            return convite_id

    return rodar(_executar())


# ---------- Convidar (RF-11) ----------


def test_convida_lista_colada(client, dados, emails):
    colado = f"ana{DOMINIO}, bia{DOMINIO};\ncaio{DOMINIO}\n\n"
    resposta = _convidar(client, dados, [colado, f"ANA{DOMINIO}", "sem-arroba"], papel="aluno")
    assert resposta.status_code == 200, resposta.text
    corpo = resposta.json()

    assert [c["email"] for c in corpo["convidados"]] == [f"{n}{DOMINIO}" for n in ("ana", "bia", "caio")]
    assert all(c["papel"] == "aluno" and c["enviado"] for c in corpo["convidados"])
    assert corpo["recusados"] == [{"email": "sem-arroba", "motivo": "email_invalido"}]
    assert "token" not in str(corpo).lower()

    assert sorted(e.para for e in emails) == sorted(c["email"] for c in corpo["convidados"])
    assert "http://cadm-a." in emails[0].texto and "Escola cadm-a" in emails[0].assunto
    # O link do e-mail abre o convite certo (UC-01)
    info = _consultar_convite(client, _token_do_email(emails[0]))
    assert info.status_code == 200
    assert info.json()["papel"] == "aluno"

    linhas = _linhas("select criado_por from convites where email = :e", e=f"bia{DOMINIO}")
    assert [linha["criado_por"] for linha in linhas] == [dados["admin-a"]]


def test_membro_ativo_e_recusado_e_desativado_pode_voltar(client, dados, emails):
    resposta = _convidar(client, dados, [f"prof-a{DOMINIO}", f"saiu-a{DOMINIO}", f"admin-b{DOMINIO}"])
    assert resposta.status_code == 200, resposta.text
    corpo = resposta.json()
    assert corpo["recusados"] == [{"email": f"prof-a{DOMINIO}", "motivo": "ja_e_membro"}]
    # Desativado (RF-16) recebe convite; quem é membro de OUTRA escola também (RN-14)
    convidados = sorted(c["email"] for c in corpo["convidados"])
    assert convidados == sorted([f"saiu-a{DOMINIO}", f"admin-b{DOMINIO}"])


def test_convite_pendente_nao_duplica(client, dados, emails):
    assert _convidar(client, dados, [f"dupla{DOMINIO}"]).json()["recusados"] == []
    segunda = _convidar(client, dados, [f"dupla{DOMINIO}"], papel="aluno").json()
    assert segunda["convidados"] == []
    assert segunda["recusados"] == [{"email": f"dupla{DOMINIO}", "motivo": "convite_pendente"}]
    assert len(emails) == 1
    assert len(_linhas("select 1 from convites where email = :e", e=f"dupla{DOMINIO}")) == 1


def test_convite_vencido_e_renovado(client, dados, emails):
    convite_id = _inserir_convite(dados, "cadm-a", f"venceu{DOMINIO}", dias=-1)
    resposta = _convidar(client, dados, [f"venceu{DOMINIO}"], papel="professor")
    assert resposta.status_code == 200, resposta.text
    convidado = resposta.json()["convidados"][0]
    assert convidado["id"] == str(convite_id)  # o mesmo convite, com prazo e papel novos
    assert convidado["papel"] == "professor"
    assert datetime.fromisoformat(convidado["expira_em"]) > datetime.now(UTC) + timedelta(days=6)
    assert _consultar_convite(client, _token_do_email(emails[0])).status_code == 200


def test_papel_admin_nao_e_convidado_pelo_admin(client, dados):
    assert _convidar(client, dados, [f"chefe{DOMINIO}"], papel="admin").status_code == 422


def test_lista_vazia_e_recusada(client, dados):
    assert client.post(
        "/escolas/convites", json={"emails": [" , \n"], "papel": "aluno"}, headers=_headers(dados)
    ).status_code == 422


def test_limite_de_emails_por_envio(client, dados, monkeypatch):
    limites = get_limits().model_copy(update={"max_convites_por_envio": 2})
    monkeypatch.setattr(escolas_service, "get_limits", lambda: limites)
    resposta = _convidar(client, dados, [f"l1{DOMINIO} l2{DOMINIO} l3{DOMINIO}"])
    assert resposta.status_code == 400
    assert resposta.json()["code"] == "MUITOS_EMAILS"
    assert _linhas("select 1 from convites where email like 'l_@%'") == []


def test_falha_na_fila_mantem_o_convite(client, dados, monkeypatch):
    async def _fila_fora(_email) -> None:
        raise ConnectionError("redis fora")

    monkeypatch.setattr(escolas_service, "agendar_email", _fila_fora)
    resposta = _convidar(client, dados, [f"semfila{DOMINIO}"])
    assert resposta.status_code == 200
    assert resposta.json()["convidados"][0]["enviado"] is False
    assert len(_linhas("select 1 from convites where email = :e", e=f"semfila{DOMINIO}")) == 1


# ---------- Permissões e isolamento ----------


@pytest.mark.parametrize("quem", ["prof-a", "aluno-a"])
def test_so_admin_convida(client, dados, quem):
    resposta = _convidar(client, dados, [f"x{DOMINIO}"], quem=quem)
    assert resposta.status_code == 403
    assert resposta.json()["code"] == "SEM_PERMISSAO"
    assert client.get("/escolas/convites", headers=_headers(dados, quem)).status_code == 403


def test_admin_de_uma_escola_nao_mexe_em_convite_da_outra(client, dados):
    convite_b = _inserir_convite(dados, "cadm-b", f"dab{DOMINIO}", dias=7)
    reenvio = client.post(f"/escolas/convites/{convite_b}/reenviar", headers=_headers(dados, "admin-a"))
    assert reenvio.status_code == 404  # o RLS esconde o convite (RN-01)

    lista_a = client.get("/escolas/convites", headers=_headers(dados, "admin-a")).json()
    assert f"dab{DOMINIO}" not in [c["email"] for c in lista_a]
    lista_b = client.get("/escolas/convites", headers=_headers(dados, "admin-b")).json()
    assert [c["email"] for c in lista_b] == [f"dab{DOMINIO}"]


# ---------- Listar e reenviar (RF-12) ----------


def test_lista_com_status(client, dados):
    _inserir_convite(dados, "cadm-a", f"st-pend{DOMINIO}", dias=3)
    _inserir_convite(dados, "cadm-a", f"st-venc{DOMINIO}", dias=-2)
    _inserir_convite(dados, "cadm-a", f"st-ok{DOMINIO}", dias=3, aceito=True)

    todos = client.get("/escolas/convites", headers=_headers(dados)).json()
    status = {c["email"]: c["status"] for c in todos}
    assert status[f"st-pend{DOMINIO}"] == "pendente"
    assert status[f"st-venc{DOMINIO}"] == "expirado"
    assert status[f"st-ok{DOMINIO}"] == "aceito"

    for filtro in ("pendente", "expirado", "aceito"):
        filtrados = client.get(f"/escolas/convites?status={filtro}", headers=_headers(dados)).json()
        assert filtrados and {c["status"] for c in filtrados} == {filtro}
    assert client.get("/escolas/convites?status=outro", headers=_headers(dados)).status_code == 422


def test_reenviar_troca_o_link_e_renova_o_prazo(client, dados, emails):
    _convidar(client, dados, [f"reenvio{DOMINIO}"])
    convite_id = _linhas("select id from convites where email = :e", e=f"reenvio{DOMINIO}")[0]["id"]
    token_antigo = _token_do_email(emails[0])

    resposta = client.post(f"/escolas/convites/{convite_id}/reenviar", headers=_headers(dados))
    assert resposta.status_code == 200, resposta.text
    assert resposta.json()["enviado"] is True
    assert len(emails) == 2 and emails[1].para == f"reenvio{DOMINIO}"

    assert _consultar_convite(client, token_antigo).status_code == 404
    assert _consultar_convite(client, _token_do_email(emails[1])).status_code == 200


def test_reenviar_convite_vencido(client, dados, emails):
    convite_id = _inserir_convite(dados, "cadm-a", f"rv-venc{DOMINIO}", dias=-1)
    resposta = client.post(f"/escolas/convites/{convite_id}/reenviar", headers=_headers(dados))
    assert resposta.status_code == 200
    assert _consultar_convite(client, _token_do_email(emails[0])).status_code == 200


def test_nao_reenvia_convite_aceito_nem_para_membro(client, dados):
    aceito = _inserir_convite(dados, "cadm-a", f"rv-ok{DOMINIO}", dias=3, aceito=True)
    resposta = client.post(f"/escolas/convites/{aceito}/reenviar", headers=_headers(dados))
    assert resposta.status_code == 409
    assert resposta.json()["code"] == "CONVITE_JA_ACEITO"

    # Entrou por outro caminho (ex.: código da disciplina) enquanto o convite estava aberto
    membro = _inserir_convite(dados, "cadm-a", f"aluno-a{DOMINIO}", dias=3)
    resposta = client.post(f"/escolas/convites/{membro}/reenviar", headers=_headers(dados))
    assert resposta.status_code == 409
    assert resposta.json()["code"] == "JA_E_MEMBRO"


def test_reenviar_convite_inexistente(client, dados):
    resposta = client.post(
        "/escolas/convites/00000000-0000-0000-0000-000000000000/reenviar", headers=_headers(dados)
    )
    assert resposta.status_code == 404
