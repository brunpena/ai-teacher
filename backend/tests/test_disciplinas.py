"""Disciplinas, professores, código e senha de acesso e alunos da disciplina.

UC-09, UC-10, UC-17, RF-13, RF-14, RF-15, RF-28, RF-45, RN-01, RN-02, RN-03, RN-10, RN-11, RN-16.

Precisa do Postgres e do Redis do docker compose.
"""

from uuid import UUID, uuid4

import pytest
import redis
from apoio import banco_disponivel, novo_client, rodar
from sqlalchemy import text

from app.config import get_settings
from app.core.security import criar_access_token, verificar_senha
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

DOMINIO = "@disc-test.br"
ESCOLAS = ("disc-a", "disc-b")
# Usuário -> (escola, papel, ativo)
MEMBROS = {
    "admin-a": ("disc-a", "admin", True),
    "prof-a": ("disc-a", "professor", True),
    "prof2-a": ("disc-a", "professor", True),
    "profinativo-a": ("disc-a", "professor", False),
    "aluno-a": ("disc-a", "aluno", True),
    "aluno2-a": ("disc-a", "aluno", True),
    "admin-b": ("disc-b", "admin", True),
    "prof-b": ("disc-b", "professor", True),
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
                        text("insert into usuarios (email, nome, senha_hash) values (:e, :n, 'x') returning id"),
                        {"e": f"{chave}{DOMINIO}", "n": chave.capitalize()},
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
def _zerar_tentativas(dados):
    r = redis.Redis.from_url(get_settings().redis_url)
    alvos = [str(dados[chave]) for chave in MEMBROS]
    chaves = [c for c in r.scan_iter("tentativas:codigo:*") if any(a in c.decode() for a in alvos)]
    if chaves:
        r.delete(*chaves)


def _h(dados, quem: str, slug: str | None = None) -> dict[str, str]:
    escola, papel, _ = MEMBROS[quem]
    token = criar_access_token(dados[quem], dados[escola], papel)
    return {"Authorization": f"Bearer {token}", "X-Escola-Slug": slug or escola}


def _sql(consulta: str, **params):
    async def _executar():
        async with get_admin_sessionmaker()() as s:
            resultado = await s.execute(text(consulta), params)
            linhas = list(resultado) if resultado.returns_rows else []
            await s.commit()
            return linhas

    return rodar(_executar())


def _criar(client, dados, nome: str = "Lógica de Programação", quem: str = "admin-a", **campos):
    return client.post("/disciplinas", json={"nome": nome, **campos}, headers=_h(dados, quem))


def _nova(client, dados, nome: str, professores: tuple[str, ...] = ("prof-a",), **campos) -> dict:
    resposta = _criar(client, dados, nome, **campos)
    assert resposta.status_code == 201, resposta.text
    disciplina = resposta.json()
    for prof in professores:
        atribuida = client.post(
            f"/disciplinas/{disciplina['id']}/professores",
            json={"usuario_id": str(dados[prof])},
            headers=_h(dados, "admin-a"),
        )
        assert atribuida.status_code == 200, atribuida.text
    return disciplina


def _matricular(dados, disciplina_id: str, quem: str, ativa: bool = True) -> None:
    escola = MEMBROS[quem][0]
    _sql(
        "insert into matriculas (disciplina_id, usuario_id, escola_id, ativa) values (:d, :u, :e, :a)",
        d=disciplina_id,
        u=dados[quem],
        e=dados[escola],
        a=ativa,
    )


def _material_pronto(dados, disciplina_id: str) -> None:
    _sql(
        "insert into materiais (escola_id, disciplina_id, enviado_por, titulo, tipo, storage_key, mime,"
        " tamanho_bytes, status) values (:e, :d, :u, 'Aula 1', 'slide', :k, 'application/pdf', 10, 'pronto')",
        e=dados["disc-a"],
        d=disciplina_id,
        u=dados["prof-a"],
        k=f"teste/{uuid4()}.pdf",
    )


# ---------- Criar (UC-09, RF-13, RF-15, RF-19) ----------


def test_admin_cria_com_codigo_senha_e_tutor(client, dados):
    resposta = _criar(client, dados, "Lógica de Programação", codigo="LP101", periodo="2027-1")
    assert resposta.status_code == 201, resposta.text
    corpo = resposta.json()
    assert corpo["codigo_acesso"].startswith("LP-") and len(corpo["codigo_acesso"]) == 7
    assert len(corpo["senha_acesso"]) == 6
    assert corpo["entradas_abertas"] is True
    assert corpo["tutor_nome"] == "Tutor de Lógica de Programação"
    assert corpo["tutor_liberado"] is False
    assert corpo["professores"] == [] and corpo["total_alunos"] == 0 and corpo["materiais_prontos"] == 0

    [(senha_hash,)] = _sql("select senha_acesso_hash from disciplinas where id = :i", i=corpo["id"])
    assert senha_hash != corpo["senha_acesso"] and verificar_senha(corpo["senha_acesso"], senha_hash)
    [tutor] = _sql(
        "select nivel_ajuda, nao_resolver_provas, escola_id from tutores where disciplina_id = :i", i=corpo["id"]
    )
    assert tutor.nivel_ajuda == "guiado" and tutor.nao_resolver_provas is True
    assert tutor.escola_id == dados["disc-a"]


def test_so_admin_cria(client, dados):
    for quem in ("prof-a", "aluno-a"):
        resposta = _criar(client, dados, "Qualquer", quem=quem)
        assert resposta.status_code == 403
        assert resposta.json()["code"] == "SEM_PERMISSAO"


def test_codigo_academico_e_periodo_repetidos(client, dados):
    assert _criar(client, dados, "Cálculo I", codigo="MAT1", periodo="2027-1").status_code == 201
    resposta = _criar(client, dados, "Cálculo I bis", codigo="MAT1", periodo="2027-1")
    assert resposta.status_code == 409
    assert resposta.json()["code"] == "DISCIPLINA_DUPLICADA"


def test_validacao_do_nome(client, dados):
    assert _criar(client, dados, "   ").status_code == 422


# ---------- Editar e arquivar (RF-13, RN-11, RN-17) ----------


def test_editar_e_arquivar(client, dados):
    disciplina = _nova(client, dados, "Estruturas de Dados")
    url = f"/disciplinas/{disciplina['id']}"

    resposta = client.patch(url, json={"nome": "Estruturas de Dados I", "descricao": "Listas"}, headers=_h(dados, "admin-a"))
    assert resposta.status_code == 200
    assert resposta.json()["nome"] == "Estruturas de Dados I"
    assert resposta.json()["descricao"] == "Listas"
    assert resposta.json()["periodo"] is None

    assert client.patch(url, json={"nome": None}, headers=_h(dados, "admin-a")).json()["code"] == "NOME_OBRIGATORIO"
    assert client.patch(url, json={"nome": "X2"}, headers=_h(dados, "prof-a")).status_code == 403

    arquivada = client.post(f"{url}/arquivar", headers=_h(dados, "admin-a"))
    assert arquivada.status_code == 200
    assert arquivada.json()["arquivada"] is True and arquivada.json()["arquivada_em"]
    # De novo não muda a data
    assert client.post(f"{url}/arquivar", headers=_h(dados, "admin-a")).json()["arquivada_em"] == arquivada.json()["arquivada_em"]
    assert client.post(f"{url}/arquivar", headers=_h(dados, "prof-a")).status_code == 403

    bloqueada = client.patch(url, json={"nome": "Outro"}, headers=_h(dados, "admin-a"))
    assert bloqueada.status_code == 409 and bloqueada.json()["code"] == "DISCIPLINA_ARQUIVADA"

    desarquivada = client.post(f"{url}/desarquivar", headers=_h(dados, "admin-a"))
    assert desarquivada.json()["arquivada"] is False and desarquivada.json()["arquivada_em"] is None


# ---------- Professores (RF-14) ----------


def test_atribuir_e_remover_professor(client, dados):
    disciplina = _nova(client, dados, "Banco de Dados", professores=())
    url = f"/disciplinas/{disciplina['id']}/professores"

    resposta = client.post(url, json={"usuario_id": str(dados["prof-a"])}, headers=_h(dados, "admin-a"))
    assert resposta.status_code == 200
    assert [p["usuario_id"] for p in resposta.json()] == [str(dados["prof-a"])]
    # De novo: não duplica
    assert len(client.post(url, json={"usuario_id": str(dados["prof-a"])}, headers=_h(dados, "admin-a")).json()) == 1

    for alvo in ("aluno-a", "profinativo-a", "prof-b", "admin-a"):
        recusa = client.post(url, json={"usuario_id": str(dados[alvo])}, headers=_h(dados, "admin-a"))
        assert recusa.status_code == 400, alvo
        assert recusa.json()["code"] == "NAO_E_PROFESSOR_DA_ESCOLA"

    assert client.post(url, json={"usuario_id": str(dados["prof2-a"])}, headers=_h(dados, "prof-a")).status_code == 403

    removido = client.delete(f"{url}/{dados['prof-a']}", headers=_h(dados, "admin-a"))
    assert removido.status_code == 200 and removido.json() == []
    nao_estava = client.delete(f"{url}/{dados['prof-a']}", headers=_h(dados, "admin-a"))
    assert nao_estava.status_code == 404 and nao_estava.json()["code"] == "PROFESSOR_NAO_ATRIBUIDO"


# ---------- Listar e detalhar (RF-28, RN-02, RN-03, RN-10) ----------


def test_cada_papel_ve_as_suas(client, dados):
    minha = _nova(client, dados, "Redes", professores=("prof-a",))
    outra = _nova(client, dados, "Sistemas Operacionais", professores=("prof2-a",))
    _matricular(dados, minha["id"], "aluno-a")
    _matricular(dados, outra["id"], "aluno-a", ativa=False)

    def _ids(quem: str, **params) -> set[str]:
        resposta = client.get("/disciplinas", params=params, headers=_h(dados, quem))
        assert resposta.status_code == 200
        return {d["id"] for d in resposta.json()}

    assert {minha["id"], outra["id"]} <= _ids("admin-a")
    assert minha["id"] in _ids("prof-a") and outra["id"] not in _ids("prof-a")
    assert _ids("aluno-a") == {minha["id"]}  # a matrícula removida não aparece
    assert _ids("aluno2-a") == set()

    [linha] = client.get("/disciplinas", headers=_h(dados, "aluno-a")).json()
    assert linha["codigo_acesso"] is None and linha["entradas_abertas"] is None
    assert linha["tutor_liberado"] is False
    _material_pronto(dados, minha["id"])
    [linha] = client.get("/disciplinas", headers=_h(dados, "aluno-a")).json()
    assert linha["tutor_liberado"] is True

    client.post(f"/disciplinas/{outra['id']}/arquivar", headers=_h(dados, "admin-a"))
    assert outra["id"] in _ids("admin-a", arquivada="true")
    assert outra["id"] not in _ids("admin-a", arquivada="false")


def test_lista_com_professores_numa_chamada(client, dados):
    """RF-28: os cards do aluno saem da lista, sem um detalhe por disciplina. E-mail só para quem gerencia."""
    disciplina = _nova(client, dados, "Grafos", professores=("prof-a", "prof2-a"))
    _matricular(dados, disciplina["id"], "aluno2-a")

    def _linha(quem: str, **params) -> dict:
        resposta = client.get("/disciplinas", params=params, headers=_h(dados, quem))
        assert resposta.status_code == 200, resposta.text
        return next(d for d in resposta.json() if d["id"] == disciplina["id"])

    assert _linha("aluno2-a")["professores"] is None  # sem o parâmetro, a lista fica leve

    do_aluno = _linha("aluno2-a", com_professores="true")["professores"]
    assert [p["nome"] for p in do_aluno] == ["Prof-a", "Prof2-a"]
    assert all(p["email"] is None for p in do_aluno)

    do_admin = _linha("admin-a", com_professores="true")["professores"]
    assert {p["email"] for p in do_admin} == {f"prof-a{DOMINIO}", f"prof2-a{DOMINIO}"}


def test_detalhe_por_papel(client, dados):
    disciplina = _nova(client, dados, "Compiladores", professores=("prof-a",))
    _matricular(dados, disciplina["id"], "aluno-a")
    url = f"/disciplinas/{disciplina['id']}"

    detalhe = client.get(url, headers=_h(dados, "prof-a")).json()
    assert detalhe["total_alunos"] == 1 and detalhe["professores"][0]["email"] == f"prof-a{DOMINIO}"

    do_aluno = client.get(url, headers=_h(dados, "aluno-a"))
    assert do_aluno.status_code == 200
    corpo = do_aluno.json()
    assert corpo["professores"][0]["nome"] == "Prof-a" and corpo["professores"][0]["email"] is None
    assert corpo["total_alunos"] is None and corpo["codigo_acesso"] is None

    sem_matricula = client.get(url, headers=_h(dados, "aluno2-a"))
    assert sem_matricula.status_code == 403 and sem_matricula.json()["code"] == "SEM_MATRICULA"
    outro_prof = client.get(url, headers=_h(dados, "prof2-a"))
    assert outro_prof.status_code == 403 and outro_prof.json()["code"] == "NAO_E_PROFESSOR_DA_DISCIPLINA"

    assert client.get(f"/disciplinas/{uuid4()}", headers=_h(dados, "admin-a")).status_code == 404


def test_outra_escola_nao_ve_a_disciplina(client, dados):
    """RN-01: o RLS esconde a disciplina de outra escola, mesmo para o admin dela."""
    disciplina = _nova(client, dados, "Segurança")
    for rota in ("", "/acesso", "/alunos", "/tutor"):
        resposta = client.get(f"/disciplinas/{disciplina['id']}{rota}", headers=_h(dados, "admin-b"))
        assert resposta.status_code == 404, rota
        assert resposta.json()["code"] == "DISCIPLINA_NAO_ENCONTRADA"
    assert disciplina["id"] not in {d["id"] for d in client.get("/disciplinas", headers=_h(dados, "admin-b")).json()}
    assert client.post(f"/disciplinas/{disciplina['id']}/arquivar", headers=_h(dados, "admin-b")).status_code == 404


# ---------- Código e senha de acesso (UC-10, RF-15, RF-45) ----------


def test_ver_e_trocar_codigo(client, dados):
    disciplina = _nova(client, dados, "Inteligência Artificial")
    url = f"/disciplinas/{disciplina['id']}/acesso"

    acesso = client.get(url, headers=_h(dados, "prof-a"))
    assert acesso.status_code == 200
    assert acesso.json() == {
        "codigo_acesso": disciplina["codigo_acesso"],
        "entradas_abertas": True,
        "senha_definida": True,
        "senha_minimo": 6,
    }
    assert client.get(url, headers=_h(dados, "prof2-a")).status_code == 403
    assert client.get(url, headers=_h(dados, "aluno-a")).json()["code"] == "SEM_PERMISSAO"

    trocado = client.patch(url, json={"codigo_acesso": " ia-2027-1 "}, headers=_h(dados, "admin-a"))
    assert trocado.status_code == 200 and trocado.json()["codigo_acesso"] == "IA-2027-1"

    for invalido in ("AB", "com espaço", "-ABC", "ÇÃO-1"):
        resposta = client.patch(url, json={"codigo_acesso": invalido}, headers=_h(dados, "prof-a"))
        assert resposta.status_code == 400, invalido
        assert resposta.json()["code"] == "CODIGO_FORMATO_INVALIDO"

    outra = _nova(client, dados, "Outra IA")
    em_uso = client.patch(
        f"/disciplinas/{outra['id']}/acesso", json={"codigo_acesso": "ia-2027-1"}, headers=_h(dados, "admin-a")
    )
    assert em_uso.status_code == 409 and em_uso.json()["code"] == "CODIGO_EM_USO"

    fechado = client.patch(url, json={"entradas_abertas": False}, headers=_h(dados, "prof-a"))
    assert fechado.json()["entradas_abertas"] is False and fechado.json()["codigo_acesso"] == "IA-2027-1"


def test_mesmo_codigo_em_escolas_diferentes(client, dados):
    """O código é único na escola, não no sistema."""
    disciplina = _nova(client, dados, "Física")
    client.patch(f"/disciplinas/{disciplina['id']}/acesso", json={"codigo_acesso": "FIS-1"}, headers=_h(dados, "admin-a"))
    na_b = client.post("/disciplinas", json={"nome": "Física B"}, headers=_h(dados, "admin-b")).json()
    resposta = client.patch(
        f"/disciplinas/{na_b['id']}/acesso", json={"codigo_acesso": "FIS-1"}, headers=_h(dados, "admin-b")
    )
    assert resposta.status_code == 200


def test_trocar_senha(client, dados):
    disciplina = _nova(client, dados, "Química")
    url = f"/disciplinas/{disciplina['id']}/acesso/senha"

    gerada = client.post(url, json={}, headers=_h(dados, "prof-a"))
    assert gerada.status_code == 200
    assert len(gerada.json()["senha_acesso"]) == 6 and gerada.json()["senha_definida"] is True
    [(senha_hash,)] = _sql("select senha_acesso_hash from disciplinas where id = :i", i=disciplina["id"])
    assert verificar_senha(gerada.json()["senha_acesso"], senha_hash)
    assert not verificar_senha(disciplina["senha_acesso"], senha_hash)

    definida = client.post(url, json={"senha": "turma2027"}, headers=_h(dados, "admin-a"))
    assert definida.json()["senha_acesso"] == "turma2027"
    curta = client.post(url, json={"senha": "abc"}, headers=_h(dados, "prof-a"))
    assert curta.status_code == 400 and curta.json()["code"] == "SENHA_CURTA"
    # Professor de outra disciplina: o SELECT ... FOR UPDATE passa pela policy de UPDATE da
    # migration 0006, a linha não aparece para ele e a troca vira 404 (nada é alterado)
    assert client.post(url, json={}, headers=_h(dados, "prof2-a")).status_code == 404

    client.post(f"/disciplinas/{disciplina['id']}/arquivar", headers=_h(dados, "admin-a"))
    assert client.post(url, json={}, headers=_h(dados, "prof-a")).json()["code"] == "DISCIPLINA_ARQUIVADA"


# ---------- Alunos da disciplina (RF-45, RN-02) ----------


def test_listar_remover_e_readmitir_aluno(client, dados):
    disciplina = _nova(client, dados, "Álgebra Linear")
    _matricular(dados, disciplina["id"], "aluno-a")
    _matricular(dados, disciplina["id"], "aluno2-a")
    base = f"/disciplinas/{disciplina['id']}"

    alunos = client.get(f"{base}/alunos", headers=_h(dados, "prof-a"))
    assert alunos.status_code == 200
    assert {a["email"] for a in alunos.json()} == {f"aluno-a{DOMINIO}", f"aluno2-a{DOMINIO}"}
    assert all(a["ativa"] for a in alunos.json())

    removido = client.post(f"{base}/alunos/{dados['aluno-a']}/remover", headers=_h(dados, "prof-a"))
    assert removido.status_code == 200
    assert removido.json()["ativa"] is False and removido.json()["removida_em"]
    # Perde o acesso, mas o registro continua (RN-02)
    assert client.get(base, headers=_h(dados, "aluno-a")).json()["code"] == "SEM_MATRICULA"
    assert [a["email"] for a in client.get(f"{base}/alunos", params={"ativa": "false"}, headers=_h(dados, "admin-a")).json()] == [f"aluno-a{DOMINIO}"]
    assert client.get(base, headers=_h(dados, "prof-a")).json()["total_alunos"] == 1

    readmitido = client.post(f"{base}/alunos/{dados['aluno-a']}/readmitir", headers=_h(dados, "admin-a"))
    assert readmitido.json()["ativa"] is True and readmitido.json()["removida_em"] is None
    assert client.get(base, headers=_h(dados, "aluno-a")).status_code == 200

    assert client.get(f"{base}/alunos", headers=_h(dados, "prof2-a")).status_code == 403
    assert client.get(f"{base}/alunos", headers=_h(dados, "aluno-a")).json()["code"] == "SEM_PERMISSAO"
    nao_matriculado = client.post(f"{base}/alunos/{dados['prof2-a']}/remover", headers=_h(dados, "prof-a"))
    assert nao_matriculado.status_code == 404 and nao_matriculado.json()["code"] == "MATRICULA_NAO_ENCONTRADA"
