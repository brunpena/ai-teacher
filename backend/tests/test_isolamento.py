"""Isolamento entre escolas: o teste mais importante do projeto.

Cria duas escolas com um aluno e uma disciplina cada e confere que nenhuma
requisição enxerga dados da outra escola, mesmo com uma query sem filtro
(quem filtra é o RLS do Postgres).

Precisa do banco do docker compose com a migration aplicada:

    docker compose -f infra/docker-compose.yml up -d postgres migrate
    pytest

Ao criar endpoints de dados de escola, acrescente-os em ROTAS_POR_ESCOLA.
"""

from uuid import UUID

import pytest
from apoio import banco_disponivel, novo_client, rodar
from fastapi import APIRouter, Depends
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import require
from app.core.security import criar_access_token
from app.core.tenancy import Tenant
from app.database import definir_usuario_ativo, get_db
from app.database.session import get_admin_sessionmaker, get_sessionmaker
from app.main import app

pytestmark = pytest.mark.skipif(not banco_disponivel(), reason="banco com a migration não disponível")

# Rota de teste que lê disciplinas SEM filtrar por escola: só o RLS separa os dados
router = APIRouter()


@router.get("/_teste/disciplinas")
async def _listar(
    tenant: Tenant = Depends(require("disciplina:ver")), db: AsyncSession = Depends(get_db)
):
    antes = (await db.execute(text("select nome from disciplinas"))).scalars().all()
    await db.commit()  # nova transação: a escola ativa precisa continuar valendo
    depois = (await db.execute(text("select nome from disciplinas"))).scalars().all()
    return {"antes": antes, "depois": depois}


@router.get("/_teste/material")
async def _criar_material(tenant: Tenant = Depends(require("material:criar"))):
    return {"ok": True}


app.include_router(router)

# Rotas com dados de escola (GET). Um item por linha: vários módulos acrescentam aqui.
# O id na rota não precisa existir: a recusa vem antes, ao conferir a escola do token.
_ID = "00000000-0000-0000-0000-000000000000"
ROTAS_POR_ESCOLA = [
    "/_teste/disciplinas",
    "/escolas/convites",
    "/escolas/membros",
    "/escolas/resumo",
    "/disciplinas",
    f"/disciplinas/{_ID}",
    f"/disciplinas/{_ID}/acesso",
    f"/disciplinas/{_ID}/alunos",
    f"/disciplinas/{_ID}/tutor",
    f"/disciplinas/{_ID}/painel",
    f"/disciplinas/{_ID}/conversas",
    f"/disciplinas/{_ID}/conversas/{_ID}/mensagens",
    f"/disciplinas/{_ID}/teste/conversas",
    f"/disciplinas/{_ID}/teste/conversas/{_ID}/mensagens",
    f"/disciplinas/{_ID}/materiais",
    f"/disciplinas/{_ID}/materiais/{_ID}",
    f"/disciplinas/{_ID}/materiais/{_ID}/download-url",
    f"/disciplinas/{_ID}/materiais/publicados",
    f"/disciplinas/{_ID}/materiais/publicados/{_ID}",
    f"/disciplinas/{_ID}/materiais/publicados/{_ID}/download-url",
    f"/disciplinas/{_ID}/conversas?material_id={_ID}",
]


@pytest.fixture(scope="module")
def escolas() -> dict[str, tuple[UUID, UUID]]:
    async def _seed() -> dict[str, tuple[UUID, UUID]]:
        async with get_admin_sessionmaker()() as s:
            ids = {}
            for slug in ("teste-a", "teste-b"):
                await s.execute(text("delete from escolas where slug = :s"), {"s": slug})
                await s.execute(text("delete from usuarios where email = :e"), {"e": f"aluno@{slug}.br"})
                escola = (
                    await s.execute(
                        text("insert into escolas (nome, slug) values (:n, :s) returning id"),
                        {"n": slug.upper(), "s": slug},
                    )
                ).scalar_one()
                aluno = (
                    await s.execute(
                        text(
                            "insert into usuarios (email, nome, senha_hash)"
                            " values (:e, 'Aluno', 'x') returning id"
                        ),
                        {"e": f"aluno@{slug}.br"},
                    )
                ).scalar_one()
                await s.execute(
                    text("insert into escola_membros values (:e, :u, 'aluno')"),
                    {"e": escola, "u": aluno},
                )
                await s.execute(
                    text(
                        "insert into disciplinas (escola_id, nome, codigo_acesso, criado_por)"
                        " values (:e, :n, 'LP-1', :u)"
                    ),
                    {"e": escola, "n": f"Lógica {slug}", "u": aluno},
                )
                ids[slug] = (escola, aluno)
            await s.commit()
            return ids

    async def _limpar() -> None:
        async with get_admin_sessionmaker()() as s:
            await s.execute(text("delete from escolas where slug in ('teste-a', 'teste-b')"))
            await s.execute(text("delete from usuarios where email like 'aluno@teste-_.br'"))
            await s.commit()

    ids = rodar(_seed())
    yield ids
    rodar(_limpar())


@pytest.fixture(scope="module")
def client() -> TestClient:
    return novo_client(app)


def _headers(escolas, dono_do_token: str, slug: str) -> dict[str, str]:
    escola_id, aluno_id = escolas[dono_do_token]
    token = criar_access_token(aluno_id, escola_id, "aluno")
    return {"Authorization": f"Bearer {token}", "X-Escola-Slug": slug}


def test_cada_escola_ve_so_os_proprios_dados(client, escolas):
    for slug in ("teste-a", "teste-b"):
        resposta = client.get("/_teste/disciplinas", headers=_headers(escolas, slug, slug))
        assert resposta.status_code == 200
        assert resposta.json() == {"antes": [f"Lógica {slug}"], "depois": [f"Lógica {slug}"]}


@pytest.mark.parametrize("rota", ROTAS_POR_ESCOLA)
def test_token_de_uma_escola_nao_serve_na_outra(client, escolas, rota):
    resposta = client.get(rota, headers=_headers(escolas, "teste-a", "teste-b"))
    assert resposta.status_code == 403
    assert resposta.json()["code"] == "ESCOLA_DIFERENTE"


def test_sem_login(client):
    resposta = client.get("/_teste/disciplinas", headers={"X-Escola-Slug": "teste-a"})
    assert resposta.status_code == 401


def test_papel_sem_permissao(client, escolas):
    resposta = client.get("/_teste/material", headers=_headers(escolas, "teste-a", "teste-a"))
    assert resposta.status_code == 403
    assert resposta.json()["code"] == "SEM_PERMISSAO"


def test_sem_escola_ativa_o_banco_nao_mostra_nada(escolas):
    async def _consultar() -> tuple[int, int]:
        # Várias sessões para reaproveitar conexões que já tiveram SET LOCAL
        for _ in range(3):
            async with get_sessionmaker()() as s:
                disciplinas = (await s.execute(text("select count(*) from disciplinas"))).scalar_one()
        async with get_sessionmaker()() as s:
            definir_usuario_ativo(s, escolas["teste-a"][1])
            vinculos = (await s.execute(text("select count(*) from escola_membros"))).scalar_one()
        return disciplinas, vinculos

    disciplinas, vinculos = rodar(_consultar())
    assert disciplinas == 0
    assert vinculos == 1  # só o próprio vínculo
