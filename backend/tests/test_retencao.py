"""Retenção das conversas depois que a disciplina é arquivada (RN-17).

A tarefa `apagar_conversas_vencidas` é chamada direto (sem worker). Ela
atravessa escolas; os testes só olham os dados das escolas `ret-a` e `ret-b`.

Precisa do Postgres do docker compose.
"""

from datetime import UTC, datetime, timedelta
from uuid import UUID
from zoneinfo import ZoneInfo

import pytest
from apoio import banco_disponivel, rodar
from sqlalchemy import text

from app.config import get_limits
from app.database.session import get_admin_sessionmaker
from app.modules.chat.tasks import apagar_conversas_vencidas
from app.worker import WorkerSettings

pytestmark = pytest.mark.skipif(not banco_disponivel(), reason="Postgres com a migration não disponível")

DOMINIO = "@retencao-test.br"
ESCOLAS = ("ret-a", "ret-b")
RETENCAO = get_limits().retencao_conversas_dias

# Disciplina -> (escola, arquivada há quantos dias; None = não arquivada)
DISCIPLINAS = {
    "vencida-a": ("ret-a", RETENCAO + 20),
    "recente-a": ("ret-a", RETENCAO - 10),
    "ativa-a": ("ret-a", None),
    "vencida-b": ("ret-b", RETENCAO + 1),
}
CONVERSAS_POR_DISCIPLINA = 2


async def _limpar(s) -> None:
    await s.execute(text("delete from escolas where slug = any(:s)"), {"s": list(ESCOLAS)})
    await s.execute(text("delete from usuarios where email like :d"), {"d": f"%{DOMINIO}"})


async def _contar(sql: str, **params) -> int:
    async with get_admin_sessionmaker()() as s:
        return (await s.execute(text(sql), params)).scalar_one()


@pytest.fixture
def dados() -> dict[str, UUID]:
    async def _seed() -> dict[str, UUID]:
        agora = datetime.now(UTC)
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
                ids[f"aluno-{slug}"] = (
                    await s.execute(
                        text("insert into usuarios (email, nome, senha_hash) values (:e, 'Aluno', 'x') returning id"),
                        {"e": f"aluno-{slug}{DOMINIO}"},
                    )
                ).scalar_one()
            for i, (chave, (slug, dias)) in enumerate(DISCIPLINAS.items()):
                arquivada_em = agora - timedelta(days=dias) if dias is not None else None
                ids[chave] = (
                    await s.execute(
                        text(
                            "insert into disciplinas (escola_id, nome, codigo_acesso, criado_por, arquivada,"
                            " arquivada_em) values (:e, :n, :c, :u, :a, :em) returning id"
                        ),
                        {
                            "e": ids[slug],
                            "n": chave,
                            "c": f"RT-{i}",
                            "u": ids[f"aluno-{slug}"],
                            "a": dias is not None,
                            "em": arquivada_em,
                        },
                    )
                ).scalar_one()
                # Uma conversa de aluno e uma de teste do professor: as duas saem na retenção
                for teste in (False, True)[:CONVERSAS_POR_DISCIPLINA]:
                    conversa = (
                        await s.execute(
                            text(
                                "insert into conversas (escola_id, disciplina_id, aluno_id, teste)"
                                " values (:e, :d, :a, :t) returning id"
                            ),
                            {"e": ids[slug], "d": ids[chave], "a": ids[f"aluno-{slug}"], "t": teste},
                        )
                    ).scalar_one()
                    for autor in ("aluno", "tutor"):
                        await s.execute(
                            text(
                                "insert into mensagens (escola_id, conversa_id, autor, conteudo)"
                                " values (:e, :c, :a, 'texto')"
                            ),
                            {"e": ids[slug], "c": conversa, "a": autor},
                        )
            await s.commit()
            return ids

    async def _teardown() -> None:
        async with get_admin_sessionmaker()() as s:
            await _limpar(s)
            await s.commit()

    yield rodar(_seed())
    rodar(_teardown())


def _conversas(dados, disciplina: str) -> int:
    return rodar(_contar("select count(*) from conversas where disciplina_id = :d", d=dados[disciplina]))


def _mensagens(dados, disciplina: str) -> int:
    return rodar(
        _contar(
            "select count(*) from mensagens m join conversas c on c.id = m.conversa_id where c.disciplina_id = :d",
            d=dados[disciplina],
        )
    )


def test_apaga_so_as_conversas_das_disciplinas_vencidas(dados):
    for chave in DISCIPLINAS:
        assert _conversas(dados, chave) == CONVERSAS_POR_DISCIPLINA

    resultado = rodar(apagar_conversas_vencidas({}))

    # Quantas por escola (também vai para o log)
    assert resultado[str(dados["ret-a"])] == CONVERSAS_POR_DISCIPLINA
    assert resultado[str(dados["ret-b"])] == CONVERSAS_POR_DISCIPLINA

    assert _conversas(dados, "vencida-a") == 0
    assert _conversas(dados, "vencida-b") == 0
    # Mensagens vão junto (cascata); a disciplina continua existindo
    assert _mensagens(dados, "vencida-a") == 0
    assert rodar(_contar("select count(*) from disciplinas where id = :d", d=dados["vencida-a"])) == 1

    # Arquivada há menos que a retenção e disciplina ativa ficam intactas
    assert _conversas(dados, "recente-a") == CONVERSAS_POR_DISCIPLINA
    assert _mensagens(dados, "recente-a") == 2 * CONVERSAS_POR_DISCIPLINA
    assert _conversas(dados, "ativa-a") == CONVERSAS_POR_DISCIPLINA


def test_rodar_de_novo_nao_apaga_mais_nada(dados):
    rodar(apagar_conversas_vencidas({}))
    segunda = rodar(apagar_conversas_vencidas({}))
    assert str(dados["ret-a"]) not in segunda
    assert _conversas(dados, "recente-a") == CONVERSAS_POR_DISCIPLINA


def test_desarquivada_nao_e_apagada(dados):
    # Desarquivar zera `arquivada`; a data antiga sozinha não conta
    rodar(
        _executar("update disciplinas set arquivada = false where id = :d", d=dados["vencida-a"])
    )
    rodar(apagar_conversas_vencidas({}))
    assert _conversas(dados, "vencida-a") == CONVERSAS_POR_DISCIPLINA
    assert _conversas(dados, "vencida-b") == 0


def test_prazo_vem_do_arquivo_de_limites(dados, monkeypatch):
    # Com uma retenção maior que a idade de todas, nada das escolas de teste sai
    monkeypatch.setattr(get_limits(), "retencao_conversas_dias", RETENCAO + 100)
    resultado = rodar(apagar_conversas_vencidas({}))
    assert str(dados["ret-a"]) not in resultado
    assert _conversas(dados, "vencida-a") == CONVERSAS_POR_DISCIPLINA


def test_tarefa_agendada_no_worker_de_madrugada():
    tarefas = {job.coroutine.__name__: job for job in WorkerSettings.cron_jobs}
    job = tarefas["apagar_conversas_vencidas"]
    assert job.hour == {3} and job.minute == {0}
    assert WorkerSettings.timezone == ZoneInfo(get_limits().fuso_limite_diario)


async def _executar(sql: str, **params) -> None:
    async with get_admin_sessionmaker()() as s:
        await s.execute(text(sql), params)
        await s.commit()
