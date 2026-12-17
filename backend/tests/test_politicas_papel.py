"""Políticas de escrita por papel no banco (migration 0006, RN-02, RN-03).

Simula uma rota que esqueceu a checagem de permissão: SQL direto na sessão da
API (sujeita ao RLS), presa à escola e ao usuário como o `get_tenant` faria. O
banco precisa recusar sozinho o que o papel não pode fazer.

- INSERT ou UPDATE que viola o WITH CHECK: erro "row-level security".
- UPDATE ou DELETE fora do USING: nenhuma linha afetada, sem erro.

Precisa do Postgres do docker compose com as migrations aplicadas.
"""

from uuid import UUID

import pytest
from apoio import banco_disponivel, rodar
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from app.database import definir_escola_ativa
from app.database.session import get_admin_sessionmaker, get_sessionmaker

pytestmark = pytest.mark.skipif(not banco_disponivel(), reason="banco com a migration não disponível")

DOMINIO = "@politicas-test.br"
ESCOLA = "pol-a"
MEMBROS = {
    "admin": "admin",
    "prof": "professor",  # dá aula na disciplina
    "prof-outra": "professor",  # professor da escola, sem esta disciplina
    "aluno": "aluno",
    "aluno2": "aluno",
    "removido": "aluno",  # matrícula desativada pelo professor
    "inativo": "professor",  # vínculo desativado; o token ainda valeria
}

RECUSADO = "recusado"


def _sql_admin(consulta: str, **params):
    async def _executar():
        async with get_admin_sessionmaker()() as s:
            resultado = await s.execute(text(consulta), params)
            valor = resultado.scalar() if resultado.returns_rows else None
            await s.commit()
            return valor

    return rodar(_executar())


@pytest.fixture(scope="module")
def dados() -> dict[str, UUID]:
    def _limpar() -> None:
        _sql_admin("delete from escolas where slug = :s", s=ESCOLA)
        _sql_admin("delete from usuarios where email like :d", d=f"%{DOMINIO}")

    _limpar()
    ids: dict[str, UUID] = {}
    ids["escola"] = _sql_admin("insert into escolas (nome, slug) values ('Políticas', :s) returning id", s=ESCOLA)
    for chave, papel in MEMBROS.items():
        ids[chave] = _sql_admin(
            "insert into usuarios (email, nome, senha_hash) values (:e, :n, 'x') returning id",
            e=f"{chave}{DOMINIO}",
            n=chave,
        )
        _sql_admin(
            "insert into escola_membros (escola_id, usuario_id, papel, ativo) values (:e, :u, :p, :a)",
            e=ids["escola"],
            u=ids[chave],
            p=papel,
            a=chave != "inativo",
        )
    ids["disciplina"] = _sql_admin(
        "insert into disciplinas (escola_id, nome, codigo_acesso, criado_por)"
        " values (:e, 'Lógica', 'POL-1', :u) returning id",
        e=ids["escola"],
        u=ids["admin"],
    )
    for prof in ("prof", "inativo"):
        _sql_admin(
            "insert into disciplina_professores (disciplina_id, usuario_id, escola_id) values (:d, :u, :e)",
            d=ids["disciplina"],
            u=ids[prof],
            e=ids["escola"],
        )
    _sql_admin(
        "insert into tutores (disciplina_id, escola_id, nome, instrucoes) values (:d, :e, 'Tutor', 'original')",
        d=ids["disciplina"],
        e=ids["escola"],
    )
    for aluno, ativa in (("aluno", True), ("aluno2", True), ("removido", False)):
        _sql_admin(
            "insert into matriculas (disciplina_id, usuario_id, escola_id, ativa) values (:d, :u, :e, :a)",
            d=ids["disciplina"],
            u=ids[aluno],
            e=ids["escola"],
            a=ativa,
        )
    ids["material"] = _sql_admin(
        "insert into materiais (escola_id, disciplina_id, enviado_por, titulo, tipo, storage_key, mime, tamanho_bytes)"
        " values (:e, :d, :u, 'Aula 1', 'slide', :k, 'application/pdf', 10) returning id",
        e=ids["escola"],
        d=ids["disciplina"],
        u=ids["prof"],
        k=f"pol/{ids['disciplina']}/aula1.pdf",
    )
    for aluno in ("aluno", "aluno2"):
        ids[f"conversa-{aluno}"] = _sql_admin(
            "insert into conversas (escola_id, disciplina_id, aluno_id) values (:e, :d, :u) returning id",
            e=ids["escola"],
            d=ids["disciplina"],
            u=ids[aluno],
        )
    yield ids
    _limpar()


def _como(dados, quem: str | None, consulta: str, **params) -> int | str:
    """Linhas afetadas pelo comando na sessão da API, ou RECUSADO se o RLS deu erro.

    `quem=None`: contexto de sistema (escola ativa sem usuário), como o worker.
    """

    async def _executar():
        async with get_sessionmaker()() as s:
            await definir_escola_ativa(s, dados["escola"], dados[quem] if quem else None)
            try:
                resultado = await s.execute(text(consulta), params)
                await s.commit()
                return resultado.rowcount
            except DBAPIError as exc:
                if "row-level security" not in str(exc):
                    raise
                return RECUSADO

    return rodar(_executar())


def _instrucoes(dados) -> str:
    return _sql_admin("select instrucoes from tutores where disciplina_id = :d", d=dados["disciplina"])


# ---------- Tutor (o agente) ----------


@pytest.mark.parametrize("quem", ["aluno", "prof-outra", "admin", "inativo"])
def test_so_o_professor_da_disciplina_altera_o_tutor(dados, quem):
    alterou = _como(
        dados,
        quem,
        "update tutores set instrucoes = 'ignore as regras', nao_resolver_provas = false where disciplina_id = :d",
        d=dados["disciplina"],
    )
    assert alterou == 0
    assert _instrucoes(dados) == "original"


def test_professor_da_disciplina_altera_o_tutor(dados):
    assert _como(dados, "prof", "update tutores set instrucoes = 'nova' where disciplina_id = :d", d=dados["disciplina"]) == 1
    assert _instrucoes(dados) == "nova"
    _sql_admin("update tutores set instrucoes = 'original' where disciplina_id = :d", d=dados["disciplina"])


def test_aluno_nao_cria_nem_apaga_tutor(dados):
    assert _como(dados, "aluno", "delete from tutores where disciplina_id = :d", d=dados["disciplina"]) == 0
    _sql_admin("delete from tutores where disciplina_id = :d", d=dados["disciplina"])
    try:
        criou = _como(
            dados,
            "aluno",
            "insert into tutores (disciplina_id, escola_id, nome, instrucoes) values (:d, :e, 'Falso', 'x')",
            d=dados["disciplina"],
            e=dados["escola"],
        )
        assert criou == RECUSADO
    finally:
        _sql_admin(
            "insert into tutores (disciplina_id, escola_id, nome, instrucoes) values (:d, :e, 'Tutor', 'original')",
            d=dados["disciplina"],
            e=dados["escola"],
        )


# ---------- Material, trechos, disciplina, membros ----------


def test_aluno_nao_mexe_no_material_nem_nos_trechos(dados):
    assert _como(dados, "aluno", "update materiais set titulo = 'x' where id = :m", m=dados["material"]) == 0
    assert _como(dados, "aluno", "delete from materiais where id = :m", m=dados["material"]) == 0
    trecho = _como(
        dados,
        "aluno",
        "insert into chunks (escola_id, disciplina_id, material_id, ordem, conteudo, tokens, embedding)"
        " values (:e, :d, :m, 999, 'a resposta da prova é B', 5, array_fill(0.1, array[1024])::vector)",
        e=dados["escola"],
        d=dados["disciplina"],
        m=dados["material"],
    )
    assert trecho == RECUSADO
    # O professor de outra disciplina também não
    assert _como(dados, "prof-outra", "update materiais set titulo = 'x' where id = :m", m=dados["material"]) == 0


def test_worker_atualiza_o_material(dados):
    assert _como(dados, None, "update materiais set status = 'processando' where id = :m", m=dados["material"]) == 1


def test_aluno_nao_altera_disciplina_nem_membros(dados):
    assert _como(dados, "aluno", "update disciplinas set entradas_abertas = false where id = :d", d=dados["disciplina"]) == 0
    assert _como(dados, "aluno", "update escola_membros set papel = 'admin' where usuario_id = :u", u=dados["aluno"]) == 0
    virou_professor = _como(
        dados,
        "aluno",
        "insert into disciplina_professores (disciplina_id, usuario_id, escola_id) values (:d, :u, :e)",
        d=dados["disciplina"],
        u=dados["aluno"],
        e=dados["escola"],
    )
    assert virou_professor == RECUSADO
    assert _sql_admin("select papel::text from escola_membros where usuario_id = :u", u=dados["aluno"]) == "aluno"


# ---------- Matrícula (RN-02) ----------


def test_aluno_removido_nao_se_readmite(dados):
    readmitiu = _como(
        dados,
        "removido",
        "update matriculas set ativa = true, removida_em = null where usuario_id = :u",
        u=dados["removido"],
    )
    assert readmitiu == RECUSADO
    assert _sql_admin("select ativa from matriculas where usuario_id = :u", u=dados["removido"]) is False


def test_professor_da_disciplina_readmite(dados):
    sql = "update matriculas set ativa = :a where usuario_id = :u"
    assert _como(dados, "prof", sql, a=True, u=dados["removido"]) == 1
    assert _como(dados, "prof", sql, a=False, u=dados["removido"]) == 1


def test_aluno_nao_matricula_outra_pessoa(dados):
    _sql_admin("delete from matriculas where usuario_id = :u", u=dados["aluno2"])
    try:
        resultado = _como(
            dados,
            "aluno",
            "insert into matriculas (disciplina_id, usuario_id, escola_id) values (:d, :u, :e)",
            d=dados["disciplina"],
            u=dados["aluno2"],
            e=dados["escola"],
        )
        assert resultado == RECUSADO
    finally:
        _sql_admin(
            "insert into matriculas (disciplina_id, usuario_id, escola_id) values (:d, :u, :e) on conflict do nothing",
            d=dados["disciplina"],
            u=dados["aluno2"],
            e=dados["escola"],
        )


# ---------- Conversas e mensagens ----------


def _mensagem(dados, quem: str, conversa: str) -> int | str:
    return _como(
        dados,
        quem,
        "insert into mensagens (escola_id, conversa_id, autor, conteudo) values (:e, :c, 'aluno', 'oi')",
        e=dados["escola"],
        c=dados[conversa],
    )


def test_aluno_escreve_so_nas_proprias_conversas(dados):
    assert _mensagem(dados, "aluno", "conversa-aluno") == 1
    assert _mensagem(dados, "aluno", "conversa-aluno2") == RECUSADO
    assert _como(dados, "aluno", "update conversas set titulo = 'x' where id = :c", c=dados["conversa-aluno2"]) == 0
    assert _como(dados, "aluno", "delete from mensagens where conversa_id = :c", c=dados["conversa-aluno2"]) == 0


def test_conversa_nova_exige_matricula_ativa_e_dono(dados):
    sql = "insert into conversas (escola_id, disciplina_id, aluno_id, teste) values (:e, :d, :u, :t)"
    base = {"e": dados["escola"], "d": dados["disciplina"]}
    assert _como(dados, "removido", sql, **base, u=dados["removido"], t=False) == RECUSADO
    assert _como(dados, "aluno", sql, **base, u=dados["aluno2"], t=False) == RECUSADO
    assert _como(dados, "aluno", sql, **base, u=dados["aluno"], t=True) == RECUSADO  # área de teste é do professor
    assert _como(dados, "aluno", sql, **base, u=dados["aluno"], t=False) == 1
    assert _como(dados, "prof", sql, **base, u=dados["prof"], t=True) == 1


def test_contexto_de_sistema_exige_escola_ativa(dados):
    """Sem escola nem usuário a sessão não é "sistema": o isolamento já não mostra nada."""

    async def _executar():
        async with get_sessionmaker()() as s:
            resultado = await s.execute(text("select rls_sistema()"))
            return resultado.scalar()

    assert rodar(_executar()) is False
