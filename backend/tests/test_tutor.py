"""Configurar o tutor da disciplina (UC-12, RF-19, RF-20, RN-03, RN-10, RN-11).

Também confere os métodos que os módulos materiais, chat e estatisticas usam
para obter a disciplina já com a regra de acesso (`DisciplinaService.obter_para_*`).

Precisa do Postgres do docker compose.
"""

from uuid import UUID, uuid4

import pytest
from apoio import banco_disponivel, novo_client, rodar
from sqlalchemy import text

from app.config import get_limits
from app.core.exceptions import AppError
from app.core.security import criar_access_token
from app.core.tenancy import Tenant
from app.database import definir_escola_ativa
from app.database.session import get_admin_sessionmaker, get_sessionmaker
from app.main import app
from app.modules.disciplinas import service as disciplinas_service
from app.modules.disciplinas.service import DisciplinaService

pytestmark = pytest.mark.skipif(not banco_disponivel(), reason="banco com a migration não disponível")

DOMINIO = "@tutor-test.br"
ESCOLAS = ("tut-a", "tut-b")
MEMBROS = {
    "admin-a": ("tut-a", "admin"),
    "prof-a": ("tut-a", "professor"),
    "prof2-a": ("tut-a", "professor"),
    "aluno-a": ("tut-a", "aluno"),
    "admin-b": ("tut-b", "admin"),
    "prof-b": ("tut-b", "professor"),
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
            for chave, (slug, papel) in MEMBROS.items():
                ids[chave] = (
                    await s.execute(
                        text("insert into usuarios (email, nome, senha_hash) values (:e, :n, 'x') returning id"),
                        {"e": f"{chave}{DOMINIO}", "n": chave},
                    )
                ).scalar_one()
                await s.execute(
                    text("insert into escola_membros (escola_id, usuario_id, papel) values (:e, :u, :p)"),
                    {"e": ids[slug], "u": ids[chave], "p": papel},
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


def _h(dados, quem: str) -> dict[str, str]:
    escola, papel = MEMBROS[quem]
    token = criar_access_token(dados[quem], dados[escola], papel)
    return {"Authorization": f"Bearer {token}", "X-Escola-Slug": escola}


def _sql(consulta: str, **params):
    async def _executar():
        async with get_admin_sessionmaker()() as s:
            resultado = await s.execute(text(consulta), params)
            linhas = list(resultado) if resultado.returns_rows else []
            await s.commit()
            return linhas

    return rodar(_executar())


def _disciplina(client, dados, nome: str = "Lógica") -> str:
    criada = client.post("/disciplinas", json={"nome": nome}, headers=_h(dados, "admin-a"))
    assert criada.status_code == 201, criada.text
    disciplina_id = criada.json()["id"]
    client.post(
        f"/disciplinas/{disciplina_id}/professores",
        json={"usuario_id": str(dados["prof-a"])},
        headers=_h(dados, "admin-a"),
    )
    return disciplina_id


def _material(dados, disciplina_id: str, status: str = "pronto") -> None:
    _sql(
        "insert into materiais (escola_id, disciplina_id, enviado_por, titulo, tipo, storage_key, mime,"
        " tamanho_bytes, status) values (:e, :d, :u, 'Aula', 'apostila', :k, 'application/pdf', 1, :s)",
        e=dados["tut-a"],
        d=disciplina_id,
        u=dados["prof-a"],
        k=f"teste/{uuid4()}.pdf",
        s=status,
    )


CONFIG = {
    "nome": "Prof. Ana (IA)",
    "instrucoes": "Explique com exemplos em Python e pergunte antes de dar a resposta.",
    "nivel_ajuda": "dica",
    "nao_resolver_provas": True,
}


def test_padrao_ao_criar(client, dados):
    disciplina_id = _disciplina(client, dados, "Algoritmos")
    resposta = client.get(f"/disciplinas/{disciplina_id}/tutor", headers=_h(dados, "prof-a"))
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["nome"] == "Tutor de Algoritmos"
    assert corpo["nivel_ajuda"] == "guiado" and corpo["nao_resolver_provas"] is True
    assert corpo["instrucoes"] == ""
    assert corpo["liberado"] is False and corpo["aviso"]


def test_professor_configura_e_tutor_libera_com_material_pronto(client, dados):
    disciplina_id = _disciplina(client, dados)
    url = f"/disciplinas/{disciplina_id}/tutor"

    salvo = client.put(url, json=CONFIG, headers=_h(dados, "prof-a"))
    assert salvo.status_code == 200, salvo.text
    corpo = salvo.json()
    assert {k: corpo[k] for k in CONFIG} == CONFIG
    # UC-12: sem material pronto salva, mas avisa (RN-10)
    assert corpo["liberado"] is False
    assert "material pronto" in corpo["aviso"]

    _material(dados, disciplina_id, status="processando")
    assert client.get(url, headers=_h(dados, "admin-a")).json()["liberado"] is False
    _material(dados, disciplina_id)
    liberado = client.get(url, headers=_h(dados, "admin-a")).json()
    assert liberado["liberado"] is True and liberado["aviso"] is None
    assert liberado["nome"] == "Prof. Ana (IA)"

    [linha] = _sql("select nivel_ajuda, instrucoes from tutores where disciplina_id = :d", d=disciplina_id)
    assert linha.nivel_ajuda == "dica" and linha.instrucoes == CONFIG["instrucoes"]


def test_permissoes(client, dados):
    disciplina_id = _disciplina(client, dados)
    url = f"/disciplinas/{disciplina_id}/tutor"

    # Admin vê, mas não configura (não é professor da disciplina)
    assert client.get(url, headers=_h(dados, "admin-a")).status_code == 200
    admin = client.put(url, json=CONFIG, headers=_h(dados, "admin-a"))
    assert admin.status_code == 403 and admin.json()["code"] == "SEM_PERMISSAO"

    # Professor de outra disciplina (RN-03)
    for metodo in ("get", "put"):
        resposta = getattr(client, metodo)(url, headers=_h(dados, "prof2-a"), **({"json": CONFIG} if metodo == "put" else {}))
        assert resposta.status_code == 403
        assert resposta.json()["code"] == "NAO_E_PROFESSOR_DA_DISCIPLINA"

    assert client.get(url, headers=_h(dados, "aluno-a")).json()["code"] == "SEM_PERMISSAO"
    # Outra escola (RN-01)
    assert client.get(url, headers=_h(dados, "admin-b")).status_code == 404
    assert client.put(url, json=CONFIG, headers=_h(dados, "prof-b")).status_code == 404


def test_validacao(client, dados, monkeypatch):
    disciplina_id = _disciplina(client, dados)
    url = f"/disciplinas/{disciplina_id}/tutor"
    assert client.put(url, json={**CONFIG, "nivel_ajuda": "total"}, headers=_h(dados, "prof-a")).status_code == 422
    assert client.put(url, json={**CONFIG, "nome": " "}, headers=_h(dados, "prof-a")).status_code == 422

    limites = get_limits().model_copy(update={"max_caracteres_instrucoes_tutor": 10})
    monkeypatch.setattr(disciplinas_service, "get_limits", lambda: limites)
    longa = client.put(url, json=CONFIG, headers=_h(dados, "prof-a"))
    assert longa.status_code == 400 and longa.json()["code"] == "INSTRUCOES_LONGAS"


def test_arquivada_nao_muda_o_tutor(client, dados):
    disciplina_id = _disciplina(client, dados)
    client.post(f"/disciplinas/{disciplina_id}/arquivar", headers=_h(dados, "admin-a"))
    resposta = client.put(f"/disciplinas/{disciplina_id}/tutor", json=CONFIG, headers=_h(dados, "prof-a"))
    assert resposta.status_code == 409 and resposta.json()["code"] == "DISCIPLINA_ARQUIVADA"
    assert client.get(f"/disciplinas/{disciplina_id}/tutor", headers=_h(dados, "prof-a")).status_code == 200


# ---------- Métodos usados pelos outros módulos ----------


def _tenant(dados, quem: str) -> Tenant:
    escola, papel = MEMBROS[quem]
    return Tenant(escola_id=dados[escola], escola_slug=escola, usuario_id=dados[quem], papel=papel)


def _chamar(dados, quem: str, metodo: str, disciplina_id: str) -> str:
    """Código do erro de `DisciplinaService.<metodo>`, ou "ok"."""
    tenant = _tenant(dados, quem)

    async def _executar() -> str:
        async with get_sessionmaker()() as s:
            await definir_escola_ativa(s, tenant.escola_id, tenant.usuario_id)
            try:
                await getattr(DisciplinaService(s), metodo)(tenant, UUID(disciplina_id))
            except AppError as exc:
                return exc.code
            return "ok"

    return rodar(_executar())


def test_obter_para_outros_modulos(client, dados):
    disciplina_id = _disciplina(client, dados, "Para módulos")
    _sql(
        "insert into matriculas (disciplina_id, usuario_id, escola_id) values (:d, :u, :e)",
        d=disciplina_id,
        u=dados["aluno-a"],
        e=dados["tut-a"],
    )

    assert _chamar(dados, "prof-a", "obter_para_professor", disciplina_id) == "ok"
    assert _chamar(dados, "admin-a", "obter_para_professor", disciplina_id) == "NAO_E_PROFESSOR_DA_DISCIPLINA"
    assert _chamar(dados, "admin-a", "obter_para_gerenciar", disciplina_id) == "ok"
    assert _chamar(dados, "prof2-a", "obter_para_gerenciar", disciplina_id) == "NAO_E_PROFESSOR_DA_DISCIPLINA"
    assert _chamar(dados, "aluno-a", "obter_para_aluno", disciplina_id) == "ok"
    assert _chamar(dados, "prof-a", "obter_para_aluno", disciplina_id) == "SEM_MATRICULA"
    assert _chamar(dados, "admin-b", "obter_para_ver", disciplina_id) == "DISCIPLINA_NAO_ENCONTRADA"

    # Perguntar exige tutor liberado (RN-10) e disciplina aberta (RN-11)
    assert _chamar(dados, "aluno-a", "obter_para_perguntar", disciplina_id) == "TUTOR_NAO_LIBERADO"
    _material(dados, disciplina_id)
    assert _chamar(dados, "aluno-a", "obter_para_perguntar", disciplina_id) == "ok"
    client.post(f"/disciplinas/{disciplina_id}/arquivar", headers=_h(dados, "admin-a"))
    assert _chamar(dados, "aluno-a", "obter_para_perguntar", disciplina_id) == "DISCIPLINA_ARQUIVADA"
    assert _chamar(dados, "aluno-a", "obter_para_aluno", disciplina_id) == "ok"  # histórico continua
