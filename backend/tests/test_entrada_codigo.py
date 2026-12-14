"""Entrar na disciplina com código e senha (UC-24, RF-01, RF-44, RN-01, RN-02, RN-11, RN-14, RN-16).

Três caminhos: aluno já logado na escola (`/disciplinas/entrar`), visitante sem
conta (`/auth/disciplina/cadastrar`) e quem tem conta mas ainda não é aluno
desta escola (`/auth/disciplina/entrar`). Inclui o limite de tentativas erradas
(RN-16, análogo ao RNF-03).

Precisa do Postgres e do Redis do docker compose.
"""

from uuid import UUID

import pytest
import redis
from apoio import banco_disponivel, novo_client, rodar
from sqlalchemy import text

from app.config import get_limits, get_settings
from app.core import email as modulo_email
from app.core.security import criar_access_token, hash_senha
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

DOMINIO = "@entrada-test.br"
ESCOLAS = ("entr-a", "entr-b")
SENHA_CONTA = "senha-forte-123"
SENHA_DISC = "turma27"
# Usuário -> (escola, papel, ativo)
MEMBROS = {
    "admin-a": ("entr-a", "admin", True),
    "prof-a": ("entr-a", "professor", True),
    "aluno-a": ("entr-a", "aluno", True),
    "aluno2-a": ("entr-a", "aluno", True),
    "saiu-a": ("entr-a", "aluno", False),
    "aluno-b": ("entr-b", "aluno", True),
    "admin-b": ("entr-b", "admin", True),
}
# Disciplina -> (escola, código, abertas, arquivada, com senha)
DISCIPLINAS = {
    "logica": ("entr-a", "LP-2027-1", True, False, True),
    "fechada": ("entr-a", "FECH-1", False, False, True),
    "arquivada": ("entr-a", "ARQ-1", True, True, True),
    "sem-senha": ("entr-a", "SEMSENHA-1", True, False, False),
    "da-b": ("entr-b", "B-2027", True, False, True),
}


async def _limpar(s) -> None:
    await s.execute(text("delete from escolas where slug = any(:s)"), {"s": list(ESCOLAS)})
    await s.execute(text("delete from usuarios where email like :d"), {"d": f"%{DOMINIO}"})


@pytest.fixture(scope="module")
def dados() -> dict[str, UUID]:
    hash_conta = hash_senha(SENHA_CONTA)
    hash_disc = hash_senha(SENHA_DISC)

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
                            "insert into usuarios (email, nome, senha_hash, termos_aceitos_em)"
                            " values (:e, :n, :h, now()) returning id"
                        ),
                        {"e": f"{chave}{DOMINIO}", "n": chave.capitalize(), "h": hash_conta},
                    )
                ).scalar_one()
                await s.execute(
                    text(
                        "insert into escola_membros (escola_id, usuario_id, papel, ativo)"
                        " values (:e, :u, :p, :a)"
                    ),
                    {"e": ids[slug], "u": ids[chave], "p": papel, "a": ativo},
                )
            for chave, (slug, codigo, abertas, arquivada, com_senha) in DISCIPLINAS.items():
                ids[chave] = (
                    await s.execute(
                        text(
                            "insert into disciplinas (escola_id, nome, codigo_acesso, senha_acesso_hash,"
                            " entradas_abertas, arquivada, criado_por)"
                            " values (:e, :n, :c, :h, :ab, :ar, :u) returning id"
                        ),
                        {
                            "e": ids[slug],
                            "n": f"Disciplina {chave}",
                            "c": codigo,
                            "h": hash_disc if com_senha else None,
                            "ab": abertas,
                            "ar": arquivada,
                            "u": ids["admin-a"],
                        },
                    )
                ).scalar_one()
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
def _zerar(dados):
    """Zera as tentativas desta suíte e as matrículas criadas por um teste anterior."""
    r = redis.Redis.from_url(get_settings().redis_url)
    alvos = [DOMINIO] + [str(dados[chave]) for chave in MEMBROS]
    chaves = [
        c for c in r.scan_iter("tentativas:*") if any(a in c.decode() for a in alvos)
    ]
    if chaves:
        r.delete(*chaves)
    _sql("delete from matriculas where escola_id = any(:e)", e=[dados[s] for s in ESCOLAS])


@pytest.fixture
def emails(monkeypatch) -> list[modulo_email.Email]:
    enviados: list[modulo_email.Email] = []

    async def _agendar(email: modulo_email.Email) -> None:
        enviados.append(email)

    monkeypatch.setattr(auth_service, "agendar_email", _agendar)
    return enviados


def _sql(consulta: str, **params):
    async def _executar():
        async with get_admin_sessionmaker()() as s:
            resultado = await s.execute(text(consulta), params)
            linhas = list(resultado) if resultado.returns_rows else []
            await s.commit()
            return linhas

    return rodar(_executar())


def _h(dados, quem: str) -> dict[str, str]:
    escola, papel, _ = MEMBROS[quem]
    token = criar_access_token(dados[quem], dados[escola], papel)
    return {"Authorization": f"Bearer {token}", "X-Escola-Slug": escola}


def _entrar(client, dados, quem: str = "aluno-a", codigo: str = "LP-2027-1", senha: str = SENHA_DISC):
    return client.post("/disciplinas/entrar", json={"codigo": codigo, "senha": senha}, headers=_h(dados, quem))


def _matricula(dados, disciplina: str, usuario_id: UUID):
    linhas = _sql(
        "select ativa from matriculas where disciplina_id = :d and usuario_id = :u",
        d=dados[disciplina],
        u=usuario_id,
    )
    return linhas[0].ativa if linhas else None


def _cadastrar(client, slug: str = "entr-a", **campos):
    corpo = {
        "codigo": "LP-2027-1",
        "senha_disciplina": SENHA_DISC,
        "nome": "Bia Nova",
        "email": f"nova{DOMINIO}",
        "senha": SENHA_CONTA,
        "aceite_termos": True,
        **campos,
    }
    return client.post("/auth/disciplina/cadastrar", json=corpo, headers={"X-Escola-Slug": slug})


def _entrar_com_conta(client, quem: str, slug: str = "entr-a", **campos):
    corpo = {
        "codigo": "LP-2027-1",
        "senha_disciplina": SENHA_DISC,
        "email": f"{quem}{DOMINIO}",
        "senha": SENHA_CONTA,
        **campos,
    }
    return client.post("/auth/disciplina/entrar", json=corpo, headers={"X-Escola-Slug": slug})


# ---------- Aluno logado (UC-24) ----------


def test_aluno_logado_entra(client, dados):
    resposta = _entrar(client, dados, codigo="lp-2027-1")  # sem diferença de maiúsculas
    assert resposta.status_code == 200, resposta.text
    assert resposta.json()["id"] == str(dados["logica"])
    assert resposta.json()["codigo_acesso"] is None
    assert _matricula(dados, "logica", dados["aluno-a"]) is True
    # De novo: não muda nada
    assert _entrar(client, dados).status_code == 200
    assert [d["id"] for d in client.get("/disciplinas", headers=_h(dados, "aluno-a")).json()] == [str(dados["logica"])]


def test_codigo_ou_senha_errados_tem_a_mesma_mensagem(client, dados):
    senha_errada = _entrar(client, dados, senha="errada")
    codigo_inexistente = _entrar(client, dados, codigo="NAO-EXISTE")
    sem_senha = _entrar(client, dados, codigo="SEMSENHA-1")
    for resposta in (senha_errada, codigo_inexistente, sem_senha):
        assert resposta.status_code == 400
        assert resposta.json() == {"code": "CODIGO_INVALIDO", "message": "Código ou senha da disciplina incorretos."}
    assert _matricula(dados, "logica", dados["aluno-a"]) is None


def test_codigo_de_outra_escola_nao_funciona(client, dados):
    """RN-01: o código da escola B não existe para quem está na escola A."""
    resposta = _entrar(client, dados, codigo="B-2027")
    assert resposta.status_code == 400 and resposta.json()["code"] == "CODIGO_INVALIDO"


def test_limite_de_tentativas_erradas(client, dados):
    limite = get_limits().tentativas_codigo_por_minuto
    for _ in range(limite):
        assert _entrar(client, dados, senha="errada").status_code == 400
    bloqueado = _entrar(client, dados)  # até a senha certa é recusada
    assert bloqueado.status_code == 429 and bloqueado.json()["code"] == "CODIGO_BLOQUEADO"
    # O bloqueio é por aluno (e IP): o colega continua entrando
    assert _entrar(client, dados, quem="aluno2-a").status_code == 200


def test_acerto_zera_as_tentativas(client, dados):
    limite = get_limits().tentativas_codigo_por_minuto
    for _ in range(limite - 1):
        _entrar(client, dados, senha="errada")
    assert _entrar(client, dados).status_code == 200
    for _ in range(limite - 1):
        _entrar(client, dados, senha="errada")
    assert _entrar(client, dados).status_code == 200


def test_entradas_fechadas_e_disciplina_arquivada(client, dados):
    fechada = _entrar(client, dados, codigo="FECH-1")
    assert fechada.status_code == 403 and fechada.json()["code"] == "ENTRADAS_FECHADAS"
    arquivada = _entrar(client, dados, codigo="ARQ-1")
    assert arquivada.status_code == 409 and arquivada.json()["code"] == "DISCIPLINA_ARQUIVADA"


def test_ja_matriculado_continua_mesmo_com_entradas_fechadas(client, dados):
    _sql(
        "insert into matriculas (disciplina_id, usuario_id, escola_id) values (:d, :u, :e)",
        d=dados["fechada"],
        u=dados["aluno-a"],
        e=dados["entr-a"],
    )
    assert _entrar(client, dados, codigo="FECH-1").status_code == 200


def test_matricula_removida_nao_volta_sozinha(client, dados):
    _sql(
        "insert into matriculas (disciplina_id, usuario_id, escola_id, ativa, removida_em)"
        " values (:d, :u, :e, false, now())",
        d=dados["logica"],
        u=dados["aluno-a"],
        e=dados["entr-a"],
    )
    resposta = _entrar(client, dados)
    assert resposta.status_code == 403 and resposta.json()["code"] == "MATRICULA_REMOVIDA"
    assert _matricula(dados, "logica", dados["aluno-a"]) is False


def test_so_aluno_usa_a_rota(client, dados):
    for quem in ("prof-a", "admin-a"):
        resposta = _entrar(client, dados, quem=quem)
        assert resposta.status_code == 403 and resposta.json()["code"] == "SEM_PERMISSAO"


# ---------- Visitante sem conta (RF-01, RF-44) ----------


def test_visitante_cria_conta_e_entra(client, dados, emails):
    resposta = _cadastrar(client)
    assert resposta.status_code == 201, resposta.text
    corpo = resposta.json()
    assert corpo["disciplina_id"] == str(dados["logica"])
    assert corpo["sessao"]["papel"] == "aluno"
    assert corpo["sessao"]["usuario"]["email_verificado"] is False
    usuario_id = UUID(corpo["sessao"]["usuario"]["id"])

    [conta] = _sql("select termos_aceitos_em, email_verificado_em from usuarios where id = :u", u=usuario_id)
    assert conta.termos_aceitos_em is not None and conta.email_verificado_em is None
    [vinculo] = _sql(
        "select papel, ativo from escola_membros where usuario_id = :u and escola_id = :e",
        u=usuario_id,
        e=dados["entr-a"],
    )
    assert vinculo.papel == "aluno" and vinculo.ativo
    assert _matricula(dados, "logica", usuario_id) is True

    # Verificação de e-mail (RF-05) e a sessão já funciona
    assert [e.para for e in emails] == [f"nova{DOMINIO}"]
    assert "/verificar-email/" in emails[0].texto
    lista = client.get(
        "/disciplinas",
        headers={"Authorization": f"Bearer {corpo['access_token']}", "X-Escola-Slug": "entr-a"},
    )
    assert [d["id"] for d in lista.json()] == [str(dados["logica"])]

    # Mesmo e-mail de novo: pede para entrar com a senha da conta
    de_novo = _cadastrar(client)
    assert de_novo.status_code == 409 and de_novo.json()["code"] == "CONTA_JA_EXISTE"


def test_email_existente_so_e_revelado_com_codigo_valido(client, dados, emails):
    resposta = _cadastrar(client, email=f"aluno-a{DOMINIO}", senha_disciplina="errada")
    assert resposta.status_code == 400 and resposta.json()["code"] == "CODIGO_INVALIDO"
    resposta = _cadastrar(client, email=f"aluno-a{DOMINIO}")
    assert resposta.status_code == 409 and resposta.json()["code"] == "CONTA_JA_EXISTE"


def test_cadastro_recusado_nao_cria_conta(client, dados, emails):
    casos = [
        ({"codigo": "FECH-1", "email": f"fech{DOMINIO}"}, 403, "ENTRADAS_FECHADAS"),
        ({"codigo": "ARQ-1", "email": f"arq{DOMINIO}"}, 409, "DISCIPLINA_ARQUIVADA"),
        ({"senha": "curta", "email": f"curta{DOMINIO}"}, 400, "SENHA_CURTA"),
        ({"aceite_termos": False, "email": f"termos{DOMINIO}"}, 400, "TERMOS_NAO_ACEITOS"),
        ({"codigo": "B-2027", "email": f"outra{DOMINIO}"}, 400, "CODIGO_INVALIDO"),
    ]
    for campos, status, code in casos:
        resposta = _cadastrar(client, **campos)
        assert resposta.status_code == status, campos
        assert resposta.json()["code"] == code
        assert _sql("select 1 from usuarios where email = :e", e=campos["email"]) == []
    assert emails == []
    assert _cadastrar(client, email="invalido").status_code == 422


def test_limite_de_tentativas_no_cadastro(client, dados, emails):
    limite = get_limits().tentativas_codigo_por_minuto
    for _ in range(limite):
        assert _cadastrar(client, email=f"bruta{DOMINIO}", senha_disciplina="errada").status_code == 400
    bloqueado = _cadastrar(client, email=f"bruta{DOMINIO}")
    assert bloqueado.status_code == 429 and bloqueado.json()["code"] == "CODIGO_BLOQUEADO"


# ---------- Conta existente, sem vínculo de aluno nesta escola (RF-44, RN-14) ----------


def test_aluno_de_outra_escola_entra_com_a_conta(client, dados):
    resposta = _entrar_com_conta(client, "aluno-b")
    assert resposta.status_code == 200, resposta.text
    assert resposta.json()["sessao"]["papel"] == "aluno"
    assert resposta.json()["sessao"]["escola"]["slug"] == "entr-a"
    assert _matricula(dados, "logica", dados["aluno-b"]) is True
    [vinculo] = _sql(
        "select papel from escola_membros where usuario_id = :u and escola_id = :e",
        u=dados["aluno-b"],
        e=dados["entr-a"],
    )
    assert vinculo.papel == "aluno"
    # O vínculo na escola de origem continua
    assert len(_sql("select 1 from escola_membros where usuario_id = :u", u=dados["aluno-b"])) == 2
    _sql("delete from escola_membros where usuario_id = :u and escola_id = :e", u=dados["aluno-b"], e=dados["entr-a"])


def test_senha_da_conta_errada(client, dados):
    resposta = _entrar_com_conta(client, "aluno-b", senha="errada")
    assert resposta.status_code == 401 and resposta.json()["code"] == "CREDENCIAIS_INVALIDAS"
    inexistente = client.post(
        "/auth/disciplina/entrar",
        json={"codigo": "LP-2027-1", "senha_disciplina": SENHA_DISC, "email": f"ninguem{DOMINIO}", "senha": "x"},
        headers={"X-Escola-Slug": "entr-a"},
    )
    assert inexistente.json() == resposta.json()
    assert _matricula(dados, "logica", dados["aluno-b"]) is None


def test_outro_papel_na_escola_e_recusado(client, dados):
    """RN-14: um papel por escola. Professor e admin daqui não viram alunos."""
    for quem in ("prof-a", "admin-a"):
        resposta = _entrar_com_conta(client, quem)
        assert resposta.status_code == 409 and resposta.json()["code"] == "PAPEL_DIFERENTE_NA_ESCOLA"
        assert _matricula(dados, "logica", dados[quem]) is None


def test_membro_desativado_nao_volta_pelo_codigo(client, dados):
    resposta = _entrar_com_conta(client, "saiu-a")
    assert resposta.status_code == 403 and resposta.json()["code"] == "MEMBRO_DESATIVADO"
    assert _matricula(dados, "logica", dados["saiu-a"]) is None


def test_aluno_da_escola_tambem_pode_usar_a_rota(client, dados):
    resposta = _entrar_com_conta(client, "aluno2-a")
    assert resposta.status_code == 200
    assert _matricula(dados, "logica", dados["aluno2-a"]) is True


def test_sem_subdominio_de_escola(client, dados):
    resposta = client.post(
        "/auth/disciplina/entrar",
        json={"codigo": "LP-2027-1", "senha_disciplina": SENHA_DISC, "email": f"aluno-b{DOMINIO}", "senha": SENHA_CONTA},
    )
    assert resposta.status_code == 403 and resposta.json()["code"] == "ESCOLA_NAO_INFORMADA"
