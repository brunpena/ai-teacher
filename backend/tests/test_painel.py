"""Painel da disciplina (UC-16, RF-38, RF-39, RN-08, RN-15) e uso por escola do superadmin (RNF-11).

Conversas e mensagens são semeadas direto no banco (sessão admin): o painel só lê.

Precisa do Postgres do docker compose.
"""

import json
from datetime import UTC, date, datetime, time, timedelta
from uuid import UUID
from zoneinfo import ZoneInfo

import pytest
from apoio import banco_disponivel, novo_client, rodar
from sqlalchemy import text

from app.config import get_limits
from app.core.security import criar_access_token
from app.database.session import get_admin_sessionmaker
from app.main import app
from app.modules.estatisticas.service import periodo

pytestmark = pytest.mark.skipif(not banco_disponivel(), reason="Postgres com a migration não disponível")

DOMINIO = "@painel-test.br"
ESCOLAS = ("painel-a", "painel-b")
# Usuário -> (escola, papel, nome). Nomes únicos para a varredura de RN-08.
MEMBROS = {
    "admin-a": ("painel-a", "admin", "Diretora Painelense"),
    "prof-a": ("painel-a", "professor", "Professora Atribuida"),
    "prof2-a": ("painel-a", "professor", "Professor Semturma"),
    "aluno1-a": ("painel-a", "aluno", "Joaquina Identificavel"),
    "aluno2-a": ("painel-a", "aluno", "Bartolomeu Rastreavel"),
    "aluno-b": ("painel-b", "aluno", "Aluno Daoutra"),
    "prof-b": ("painel-b", "professor", "Prof Daoutra"),
}
FONTE = [{"chunk_id": 1, "material_id": "00000000-0000-0000-0000-000000000001", "titulo": "Aula 1", "pagina": 3}]
FUSO = get_limits().fuso_limite_diario


def _no_dia(dias_atras: int, minuto: int = 0) -> datetime:
    """Meio-dia (horário de Brasília) de `dias_atras` dias atrás, mais alguns minutos."""
    zona = ZoneInfo(FUSO)
    hoje = datetime.now(zona).date()
    return datetime.combine(hoje - timedelta(days=dias_atras), time(12, minuto), tzinfo=zona)


def _hoje() -> date:
    return datetime.now(ZoneInfo(FUSO)).date()


async def _limpar(s) -> None:
    await s.execute(text("delete from escolas where slug = any(:s)"), {"s": list(ESCOLAS)})
    await s.execute(text("delete from usuarios where email like :d"), {"d": f"%{DOMINIO}"})


async def _conversa(s, escola, disciplina, dono, mensagens, teste: bool = False) -> UUID:
    conversa = (
        await s.execute(
            text(
                "insert into conversas (escola_id, disciplina_id, aluno_id, titulo, teste)"
                " values (:e, :d, :a, 'Conversa', :t) returning id"
            ),
            {"e": escola, "d": disciplina, "a": dono, "t": teste},
        )
    ).scalar_one()
    for m in mensagens:
        await s.execute(
            text(
                "insert into mensagens (escola_id, conversa_id, autor, conteudo, fontes, pergunta_nova,"
                " pergunta_reescrita, assunto, avaliacao, tokens_entrada, tokens_saida, criado_em)"
                " values (:e, :c, :autor, :conteudo, cast(:fontes as jsonb), :nova, :reescrita, :assunto,"
                " :avaliacao, :te, :ts, :em)"
            ),
            {
                "e": escola,
                "c": conversa,
                "autor": m["autor"],
                "conteudo": m["conteudo"],
                "fontes": json.dumps(m.get("fontes", [])),
                "nova": m.get("nova"),
                "reescrita": m.get("reescrita"),
                "assunto": m.get("assunto"),
                "avaliacao": m.get("avaliacao"),
                "te": m.get("te"),
                "ts": m.get("ts"),
                "em": m["em"],
            },
        )
    return conversa


def _aluno(conteudo, em, nova=True, assunto=None, reescrita=None):
    return {"autor": "aluno", "conteudo": conteudo, "em": em, "nova": nova, "assunto": assunto, "reescrita": reescrita}


def _tutor(conteudo, em, fontes=FONTE, avaliacao=None):
    return {"autor": "tutor", "conteudo": conteudo, "em": em, "fontes": fontes, "avaliacao": avaliacao, "te": 100, "ts": 50}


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
            for chave, (slug, papel, nome) in MEMBROS.items():
                ids[chave] = (
                    await s.execute(
                        text("insert into usuarios (email, nome, senha_hash) values (:e, :n, 'x') returning id"),
                        {"e": f"{chave}{DOMINIO}", "n": nome},
                    )
                ).scalar_one()
                await s.execute(
                    text("insert into escola_membros (escola_id, usuario_id, papel) values (:e, :u, :p)"),
                    {"e": ids[slug], "u": ids[chave], "p": papel},
                )
            for chave, slug, codigo, prof in (
                ("disc", "painel-a", "PA-1", "prof-a"),
                ("disc2", "painel-a", "PA-2", "prof-a"),
                ("disc-b", "painel-b", "PB-1", "prof-b"),
            ):
                ids[chave] = (
                    await s.execute(
                        text(
                            "insert into disciplinas (escola_id, nome, codigo_acesso, criado_por)"
                            " values (:e, :n, :c, :u) returning id"
                        ),
                        {"e": ids[slug], "n": f"Disciplina {chave}", "c": codigo, "u": ids["admin-a"]},
                    )
                ).scalar_one()
                await s.execute(
                    text("insert into disciplina_professores (disciplina_id, usuario_id, escola_id) values (:d, :u, :e)"),
                    {"d": ids[chave], "u": ids[prof], "e": ids[slug]},
                )

            a, d = ids["painel-a"], ids["disc"]
            ids["conv1"] = await _conversa(s, a, d, ids["aluno1-a"], [
                _aluno("O que é uma variável?", _no_dia(0, 0), assunto="Variáveis"),
                _tutor("Variável guarda um valor.", _no_dia(0, 1), avaliacao=1),
                _aluno("e uma constante?", _no_dia(0, 2), nova=False, assunto="Variáveis",
                       reescrita="O que é uma constante em programação?"),
                _tutor("Não encontrei isso no material da disciplina.", _no_dia(0, 3), fontes=[], avaliacao=-1),
            ])
            ids["conv2"] = await _conversa(s, a, d, ids["aluno2-a"], [
                _aluno("Como funciona um laço for?", _no_dia(2), assunto="Laços"),
                _tutor("O for repete um bloco.", _no_dia(2, 1)),
                # Mensagem antiga sem classificação (null) conta como pergunta (RN-15)
                _aluno("O que é recursão?", _no_dia(3), nova=None, assunto="Recursão"),
                _tutor("Não encontrei recursão no material.", _no_dia(3, 1), fontes=[]),
            ])
            # Fora dos 7 dias, dentro dos 30
            ids["conv3"] = await _conversa(s, a, d, ids["aluno1-a"], [
                _aluno("Para que serve uma variável global?", _no_dia(10), assunto="Variáveis"),
                _tutor("Ela é visível em todo o programa.", _no_dia(10, 1)),
            ])
            # Fora dos 30 dias
            await _conversa(s, a, d, ids["aluno2-a"], [
                _aluno("Pergunta muito antiga", _no_dia(40), assunto="Antigo"),
                _tutor("Resposta antiga", _no_dia(40, 1), fontes=[]),
            ])
            # Área de teste do professor: nunca entra no painel nem no uso (UC-15)
            await _conversa(s, a, d, ids["prof-a"], [
                _aluno("Pergunta de teste do professor", _no_dia(0, 10), assunto="Teste"),
                _tutor("Resposta de teste", _no_dia(0, 11), fontes=[], avaliacao=-1),
            ], teste=True)
            # Outra disciplina da mesma escola
            await _conversa(s, a, ids["disc2"], ids["aluno1-a"], [
                _aluno("Pergunta de outra disciplina", _no_dia(0, 20), assunto="Outra"),
                _tutor("Resposta de outra disciplina", _no_dia(0, 21), fontes=[], avaliacao=-1),
            ])
            # Outra escola
            await _conversa(s, ids["painel-b"], ids["disc-b"], ids["aluno-b"], [
                _aluno("Pergunta da outra escola", _no_dia(1), assunto="Outra escola"),
                _tutor("Resposta da outra escola", _no_dia(1, 1), fontes=[], avaliacao=-1),
            ])
            ids["super"] = (
                await s.execute(
                    text(
                        "insert into usuarios (email, nome, senha_hash, is_superadmin)"
                        " values (:e, 'Super', 'x', true) returning id"
                    ),
                    {"e": f"super{DOMINIO}"},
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


def _h(dados, quem: str, slug: str | None = None) -> dict[str, str]:
    escola, papel, _ = MEMBROS[quem]
    token = criar_access_token(dados[quem], dados[escola], papel)
    return {"Authorization": f"Bearer {token}", "X-Escola-Slug": slug or escola}


def _painel(client, dados, quem: str = "prof-a", disciplina: str = "disc", **params):
    return client.get(f"/disciplinas/{dados[disciplina]}/painel", params=params, headers=_h(dados, quem))


# ---------- Números e listas (RF-38, RF-39, RN-15) ----------


def test_painel_de_7_dias(client, dados):
    resposta = _painel(client, dados, dias=7)
    assert resposta.status_code == 200, resposta.text
    painel = resposta.json()

    hoje = _hoje()
    assert painel["dias"] == 7
    assert painel["desde"] == (hoje - timedelta(days=6)).isoformat()
    assert painel["ate"] == hoje.isoformat()
    assert painel["alunos_ativos"] == 2
    # A continuação ("e uma constante?") não conta; a sem classificação conta (RN-15)
    assert painel["perguntas"] == 3
    assert painel["respostas_sem_fonte"] == 2
    assert painel["avaliacoes_positivas"] == 1
    assert painel["avaliacoes_negativas"] == 1

    # Todos os dias do período, com zeros, do mais antigo a hoje
    serie = painel["perguntas_por_dia"]
    assert [p["data"] for p in serie] == [(hoje - timedelta(days=6 - i)).isoformat() for i in range(7)]
    por_dia = {p["data"]: p["perguntas"] for p in serie}
    assert por_dia[hoje.isoformat()] == 1
    assert por_dia[(hoje - timedelta(days=2)).isoformat()] == 1
    assert por_dia[(hoje - timedelta(days=3)).isoformat()] == 1
    assert sum(por_dia.values()) == 3

    assert painel["assuntos"] == [
        {"assunto": "Laços", "perguntas": 1},
        {"assunto": "Recursão", "perguntas": 1},
        {"assunto": "Variáveis", "perguntas": 1},
    ]

    # Mais recentes primeiro; a pergunta é a do aluno logo antes da resposta sem fonte
    sem_fonte = painel["sem_fonte"]
    assert [s["pergunta"] for s in sem_fonte] == ["e uma constante?", "O que é recursão?"]
    assert sem_fonte[0]["pergunta_reescrita"] == "O que é uma constante em programação?"
    assert sem_fonte[0]["assunto"] == "Variáveis"
    assert sem_fonte[1]["assunto"] == "Recursão"

    assert len(painel["avaliadas_negativamente"]) == 1
    negativa = painel["avaliadas_negativamente"][0]
    assert negativa["pergunta"] == "e uma constante?"
    assert negativa["resposta"] == "Não encontrei isso no material da disciplina."


def test_painel_de_30_dias(client, dados):
    painel = _painel(client, dados, dias=30).json()
    assert painel["dias"] == 30
    assert len(painel["perguntas_por_dia"]) == 30
    assert painel["alunos_ativos"] == 2
    assert painel["perguntas"] == 4
    assert painel["assuntos"][0] == {"assunto": "Variáveis", "perguntas": 2}
    # A pergunta de 40 dias atrás fica de fora
    assert "Antigo" not in {a["assunto"] for a in painel["assuntos"]}
    assert painel["respostas_sem_fonte"] == 2


def test_sem_dias_usa_o_menor_periodo(client, dados):
    painel = _painel(client, dados).json()
    assert painel["dias"] == min(get_limits().periodos_painel_dias)


def test_periodo_fora_da_lista_e_recusado(client, dados):
    resposta = _painel(client, dados, dias=15)
    assert resposta.status_code == 400
    assert resposta.json()["code"] == "PERIODO_INVALIDO"


def test_listas_respeitam_o_maximo(client, dados, monkeypatch):
    monkeypatch.setattr(get_limits(), "max_itens_painel", 1)
    painel = _painel(client, dados, dias=30).json()
    assert len(painel["assuntos"]) == 1
    assert len(painel["sem_fonte"]) == 1
    assert painel["perguntas"] == 4  # os números não são cortados


def test_disciplina_sem_conversas_tem_tudo_zerado(client, dados):
    async def _nova() -> UUID:
        async with get_admin_sessionmaker()() as s:
            disciplina = (
                await s.execute(
                    text(
                        "insert into disciplinas (escola_id, nome, codigo_acesso, criado_por)"
                        " values (:e, 'Vazia', 'PA-V', :u) returning id"
                    ),
                    {"e": dados["painel-a"], "u": dados["admin-a"]},
                )
            ).scalar_one()
            await s.commit()
            return disciplina

    disciplina = rodar(_nova())
    resposta = client.get(f"/disciplinas/{disciplina}/painel?dias=7", headers=_h(dados, "admin-a"))
    assert resposta.status_code == 200
    painel = resposta.json()
    assert painel["perguntas"] == painel["alunos_ativos"] == painel["respostas_sem_fonte"] == 0
    assert [p["perguntas"] for p in painel["perguntas_por_dia"]] == [0] * 7
    assert painel["assuntos"] == painel["sem_fonte"] == painel["avaliadas_negativamente"] == []


# ---------- Quem vê (RN-03, RN-01) ----------


def test_admin_ve_o_painel(client, dados):
    resposta = _painel(client, dados, quem="admin-a", dias=7)
    assert resposta.status_code == 200
    assert resposta.json()["perguntas"] == 3


def test_professor_de_outra_disciplina_nao_ve(client, dados):
    resposta = _painel(client, dados, quem="prof2-a", dias=7)
    assert resposta.status_code == 403
    assert resposta.json()["code"] == "NAO_E_PROFESSOR_DA_DISCIPLINA"


def test_aluno_nao_ve(client, dados):
    resposta = _painel(client, dados, quem="aluno1-a", dias=7)
    assert resposta.status_code == 403
    assert resposta.json()["code"] == "SEM_PERMISSAO"


def test_disciplina_de_outra_escola_da_404(client, dados):
    resposta = _painel(client, dados, quem="admin-a", disciplina="disc-b", dias=7)
    assert resposta.status_code == 404
    assert resposta.json()["code"] == "DISCIPLINA_NAO_ENCONTRADA"


def test_token_de_outra_escola_e_recusado(client, dados):
    resposta = client.get(
        f"/disciplinas/{dados['disc']}/painel", headers=_h(dados, "prof-b", slug="painel-a")
    )
    assert resposta.status_code == 403
    assert resposta.json()["code"] == "ESCOLA_DIFERENTE"


# ---------- RN-08: nada que identifique o aluno ----------

_CHAVES_PROIBIDAS = {"aluno_id", "usuario_id", "conversa_id", "mensagem_id", "id", "nome", "email", "aluno", "autor"}


def _chaves(valor) -> set[str]:
    if isinstance(valor, dict):
        return set(valor) | {c for v in valor.values() for c in _chaves(v)}
    if isinstance(valor, list):
        return {c for v in valor for c in _chaves(v)}
    return set()


@pytest.mark.parametrize("dias", [7, 30])
def test_painel_nao_identifica_o_aluno(client, dados, dias):
    resposta = _painel(client, dados, dias=dias)
    corpo = resposta.text
    for chave in ("aluno1-a", "aluno2-a", "conv1", "conv2", "conv3"):
        assert str(dados[chave]) not in corpo
    for chave in ("aluno1-a", "aluno2-a"):
        nome = MEMBROS[chave][2]
        assert nome not in corpo
        assert nome.split()[0] not in corpo
        assert f"{chave}{DOMINIO}" not in corpo
    assert DOMINIO not in corpo
    assert not (_chaves(resposta.json()) & _CHAVES_PROIBIDAS)


# ---------- Período no fuso de Brasília ----------


def test_periodo_usa_o_fuso_de_brasilia():
    # 01h UTC do dia 14 ainda é dia 13 em Brasília
    datas, inicio = periodo(7, "America/Sao_Paulo", datetime(2026, 12, 14, 1, 0, tzinfo=UTC))
    assert datas[0] == date(2026, 12, 7)
    assert datas[-1] == date(2026, 12, 13)
    assert len(datas) == 7
    assert inicio == datetime(2026, 12, 7, 3, 0, tzinfo=UTC)


# ---------- Uso por escola do superadmin (RNF-11) ----------


def _h_super(dados) -> dict[str, str]:
    return {"Authorization": f"Bearer {criar_access_token(dados['super'], None, None, is_superadmin=True)}"}


def test_superadmin_ve_o_uso_por_escola(client, dados):
    resposta = client.get("/superadmin/uso?dias=30", headers=_h_super(dados))
    assert resposta.status_code == 200, resposta.text
    uso = resposta.json()
    assert uso["dias"] == 30
    por_slug = {e["slug"]: e for e in uso["escolas"]}

    # painel-a, 30 dias, sem a conversa de teste: conv1 (2 respostas), conv2 (2), conv3 (1)
    # e a da outra disciplina (1) → 6 respostas com tokens
    a = por_slug["painel-a"]
    assert a["tokens_entrada"] == 6 * 100
    assert a["tokens_saida"] == 6 * 50
    assert a["alunos_ativos"] == 2
    assert a["tokens_por_aluno_ativo"] == (6 * 150) // 2

    b = por_slug["painel-b"]
    assert (b["tokens_entrada"], b["tokens_saida"], b["alunos_ativos"]) == (100, 50, 1)
    assert b["tokens_por_aluno_ativo"] == 150


def test_uso_de_7_dias(client, dados):
    uso = client.get("/superadmin/uso?dias=7", headers=_h_super(dados)).json()
    a = {e["slug"]: e for e in uso["escolas"]}["painel-a"]
    # conv1 (2), conv2 (2), disc2 (1); conv3 tem 10 dias
    assert a["tokens_entrada"] == 5 * 100
    assert a["alunos_ativos"] == 2


def test_uso_sem_dias_usa_o_maior_periodo(client, dados):
    uso = client.get("/superadmin/uso", headers=_h_super(dados)).json()
    assert uso["dias"] == max(get_limits().periodos_painel_dias)


def test_uso_com_periodo_invalido(client, dados):
    resposta = client.get("/superadmin/uso?dias=3", headers=_h_super(dados))
    assert resposta.status_code == 400
    assert resposta.json()["code"] == "PERIODO_INVALIDO"


def test_uso_so_para_superadmin(client, dados):
    resposta = client.get("/superadmin/uso", headers=_h(dados, "admin-a"))
    assert resposta.status_code == 403
    assert resposta.json()["code"] == "SOMENTE_SUPERADMIN"
    assert client.get("/superadmin/uso").status_code == 401
