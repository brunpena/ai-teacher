"""Jornada ponta a ponta só pela API HTTP: da escola nova até a disciplina arquivada.

Junta o que os módulos fazem separados e confere que um entende o outro:
- os trechos que o worker grava (título do material, status, página a partir de 1,
  dimensão do embedding) são os que a busca do chat encontra;
- o que o chat grava de verdade (`pergunta_nova`, `assunto`, `fontes=[]` na resposta
  sem fonte, tokens) é o que o painel do professor e o uso por escola leem.

UC-01, UC-06, UC-08, UC-09, UC-10, UC-12, UC-13, UC-14, UC-15, UC-16, UC-17, UC-18,
UC-19, UC-20, UC-22, UC-24; RN-01, RN-04, RN-05, RN-08, RN-10, RN-11, RN-12, RN-15;
RNF-02, RNF-11.

Storage S3 real (URL pré-assinada + PUT), worker chamado direto (sem fila) e IA falsa:
embeddings e LLM por monkeypatch. Precisa do Postgres, do Redis e do storage do docker compose.
"""

import hashlib
import json
import re
from uuid import UUID

import httpx
import pymupdf
import pytest
import redis
from apoio import banco_disponivel, novo_client, rodar
from sqlalchemy import text

from app.config import get_settings
from app.core.ai.llm import UsoTokens
from app.core.security import hash_senha
from app.core.storage import get_s3
from app.database.session import get_admin_sessionmaker
from app.main import app
from app.modules.auth import service as auth_service
from app.modules.chat import service as chat_service
from app.modules.escolas import service as escolas_service
from app.modules.materiais import service as materiais_service
from app.modules.materiais import tasks as materiais_tasks
from app.modules.materiais.models import EMBEDDING_DIM
from app.modules.materiais.tasks import processar_material


def _redis_disponivel() -> bool:
    try:
        return bool(redis.Redis.from_url(get_settings().redis_url).ping())
    except redis.RedisError:
        return False


def _storage_disponivel() -> bool:
    try:
        get_s3().head_bucket(Bucket=get_settings().s3_bucket)
        return True
    except Exception:
        return False


pytestmark = pytest.mark.skipif(
    not (banco_disponivel() and _redis_disponivel() and _storage_disponivel()),
    reason="Postgres com a migration, Redis e storage S3 não disponíveis",
)

DOMINIO = "@jornada-test.br"
ESCOLAS = ("jor-a", "jor-b")
SENHA = "senha-forte-123"
PDF = "application/pdf"

# Vetores falsos: cada assunto é um eixo, então a similaridade é previsível
LACO, VETOR, OUTRO, NADA = 0, 1, 8, 9  # OUTRO: texto do material sem assunto conhecido


def _vetor(eixo: int) -> list[float]:
    v = [0.0] * EMBEDDING_DIM
    v[eixo] = 1.0
    return v


def _eixo(texto: str, padrao: int = NADA) -> int:
    minusculo = texto.lower()
    if "laco" in minusculo or "for" in minusculo.split():
        return LACO
    if "vetor" in minusculo:
        return VETOR
    return padrao


# =====================================================================
# Fixtures
# =====================================================================


async def _limpar(s) -> None:
    await s.execute(text("delete from escolas where slug = any(:s)"), {"s": list(ESCOLAS)})
    await s.execute(text("delete from usuarios where email like :d"), {"d": f"%{DOMINIO}"})


def _sql(consulta: str, **params):
    async def _executar():
        async with get_admin_sessionmaker()() as s:
            resultado = await s.execute(text(consulta), params)
            linhas = list(resultado) if resultado.returns_rows else []
            await s.commit()
            return linhas

    return rodar(_executar())


def _limpar_externos() -> None:
    """Arquivos no storage e contadores do limite diário das escolas da jornada."""
    ids = [linha.id for linha in _sql("select id from escolas where slug = any(:s)", s=list(ESCOLAS))]
    s3, bucket = get_s3(), get_settings().s3_bucket
    r = redis.Redis.from_url(get_settings().redis_url)
    for escola_id in ids:
        for objeto in s3.list_objects_v2(Bucket=bucket, Prefix=f"escolas/{escola_id}/").get("Contents", []):
            s3.delete_object(Bucket=bucket, Key=objeto["Key"])
        for chave in r.scan_iter(f"chat:msgs-dia:{escola_id}:*"):
            r.delete(chave)


@pytest.fixture(scope="module")
def ambiente():
    """Só o superadmin vem do banco (não há cadastro de superadmin pela API)."""

    async def _seed() -> None:
        async with get_admin_sessionmaker()() as s:
            await _limpar(s)
            await s.execute(
                text(
                    "insert into usuarios (email, nome, senha_hash, is_superadmin)"
                    " values (:e, 'Super', :h, true)"
                ),
                {"e": f"super{DOMINIO}", "h": hash_senha(SENHA)},
            )
            await s.commit()

    async def _teardown() -> None:
        async with get_admin_sessionmaker()() as s:
            await _limpar(s)
            await s.commit()

    _limpar_externos()
    rodar(_seed())
    yield
    _limpar_externos()
    rodar(_teardown())


@pytest.fixture
def client(ambiente):
    with novo_client(app) as c:
        yield c


@pytest.fixture
def emails(monkeypatch) -> list:
    enviados: list = []

    async def _agendar(email) -> None:
        enviados.append(email)

    monkeypatch.setattr(escolas_service, "agendar_email", _agendar)
    monkeypatch.setattr(auth_service, "agendar_email", _agendar)  # verificação de e-mail do aluno
    return enviados


@pytest.fixture
def fila(monkeypatch) -> list[tuple]:
    chamadas: list[tuple] = []

    async def _enfileirar(tarefa, *args, **kwargs):
        chamadas.append((tarefa, *args))

    monkeypatch.setattr(materiais_service, "enfileirar", _enfileirar)
    return chamadas


class IAFalsa:
    """Embeddings por palavra-chave, LLM que cita o trecho [1] e classificação programável."""

    def __init__(self):
        self.classificacoes: list[dict] = []
        self.prompts: list[list[dict]] = []
        self.consultas: list[str] = []

    async def embed_texts(self, textos: list[str]) -> list[list[float]]:
        return [_vetor(_eixo(t, OUTRO)) for t in textos]

    async def embed_query(self, texto: str) -> list[float]:
        self.consultas.append(texto)
        return _vetor(_eixo(texto))

    async def chat(self, mensagens, *, uso: UsoTokens | None = None, **_):
        if uso is not None:
            uso.tokens_entrada, uso.tokens_saida = 20, 5
        if mensagens[0]["content"] == chat_service.PROMPT_ESCOPO:
            return '{"decisao": "permitir"}'  # checagem de escopo (UC-18), em paralelo com a busca
        if mensagens[0]["content"] == chat_service.PROMPT_ASSUNTO:
            return '{"assunto": "lacos de repeticao"}'
        return json.dumps(self.classificacoes.pop(0))

    async def chat_stream(self, mensagens, *, uso: UsoTokens | None = None, **_):
        self.prompts.append(mensagens)
        for pedaco in ("Segundo o material, ", "o for repete um bloco [1]."):
            yield pedaco
        if uso is not None:
            uso.modelo, uso.tokens_entrada, uso.tokens_saida = "modelo-falso", 300, 40


@pytest.fixture
def ia(monkeypatch) -> IAFalsa:
    falsa = IAFalsa()
    monkeypatch.setattr(materiais_tasks, "embed_texts", falsa.embed_texts)
    monkeypatch.setattr(chat_service, "embed_query", falsa.embed_query)
    monkeypatch.setattr(chat_service, "chat", falsa.chat)
    monkeypatch.setattr(chat_service, "chat_stream", falsa.chat_stream)
    return falsa


# =====================================================================
# Apoio
# =====================================================================


class Pessoa:
    def __init__(self, tokens: dict, slug: str | None):
        self.token = tokens["access_token"]
        self.id = tokens["sessao"]["usuario"]["id"]
        self.slug = slug

    def h(self, slug: str | None = None) -> dict[str, str]:
        headers = {"Authorization": f"Bearer {self.token}"}
        if slug or self.slug:
            headers["X-Escola-Slug"] = slug or self.slug
        return headers


def _ok(resposta, esperado: int = 200):
    assert resposta.status_code == esperado, resposta.text
    return resposta.json() if resposta.content else None


def _token_do_convite(email) -> str:
    return re.search(r"/convite/(\S+)", email.texto).group(1)


def _aceitar(client, email, slug: str, nome: str) -> Pessoa:
    corpo = {"token": _token_do_convite(email), "senha": SENHA, "nome": nome, "aceite_termos": True}
    tokens = _ok(client.post("/auth/convites/aceitar", json=corpo, headers={"X-Escola-Slug": slug}))
    return Pessoa(tokens, slug)


def _cadastrar_escola(client, superadmin: Pessoa, emails: list, slug: str) -> Pessoa:
    """UC-06: superadmin cria a escola; o primeiro admin aceita o convite (UC-01)."""
    antes = len(emails)
    _ok(
        client.post(
            "/superadmin/escolas",
            json={"nome": f"Escola {slug}", "slug": slug, "email_admin": f"admin-{slug}{DOMINIO}"},
            headers=superadmin.h(),
        ),
        201,
    )
    assert len(emails) == antes + 1
    return _aceitar(client, emails[-1], slug, f"Admin {slug}")


def _convidar(client, admin: Pessoa, emails: list, email: str, papel: str, nome: str) -> Pessoa:
    """UC-08: admin convida; o convidado aceita (UC-01)."""
    antes = len(emails)
    criados = _ok(client.post("/escolas/convites", json={"emails": [email], "papel": papel}, headers=admin.h()))
    assert [c["email"] for c in criados["convidados"]] == [email]
    assert len(emails) == antes + 1
    return _aceitar(client, emails[-1], admin.slug, nome)


def _pdf(paginas: list[str]) -> bytes:
    documento = pymupdf.open()
    for conteudo in paginas:
        documento.new_page().insert_text((72, 72), conteudo, fontname="helv", fontsize=11)
    dados = documento.tobytes()
    documento.close()
    return dados


def _enviar_material(client, professor: Pessoa, disciplina_id: str, conteudo: bytes, nome: str, titulo: str):
    """UC-13 pelo caminho real: URL pré-assinada, PUT no storage e confirmação."""
    sha = hashlib.sha256(conteudo).hexdigest()
    pedido = _ok(
        client.post(
            f"/disciplinas/{disciplina_id}/materiais/upload-url",
            json={"nome_arquivo": nome, "tipo": "apostila", "tamanho_bytes": len(conteudo),
                  "content_type": PDF, "sha256": sha},
            headers=professor.h(),
        )
    )
    assert httpx.put(pedido["url"], content=conteudo, headers=pedido["headers"]).status_code == 200
    return _ok(
        client.post(
            f"/disciplinas/{disciplina_id}/materiais",
            json={"material_id": pedido["material_id"], "tipo": "apostila", "nome_arquivo": nome,
                  "sha256": sha, "titulo": titulo},
            headers=professor.h(),
        ),
        201,
    )


def _eventos(corpo: str) -> list[tuple[str, dict]]:
    eventos = []
    for bloco in corpo.strip().split("\n\n"):
        nome = dados = None
        for linha in bloco.split("\n"):
            if linha.startswith("event: "):
                nome = linha[7:]
            elif linha.startswith("data: "):
                dados = json.loads(linha[6:])
        eventos.append((nome, dados))
    return eventos


def _perguntar(client, pessoa: Pessoa, caminho: str, conteudo: str) -> dict[str, dict]:
    """Envia a mensagem (SSE) e devolve os eventos por nome; o texto dos `token` vem junto."""
    resposta = client.post(caminho, json={"conteudo": conteudo}, headers=pessoa.h())
    assert resposta.status_code == 200, resposta.text
    assert resposta.headers["content-type"].startswith("text/event-stream")
    eventos = _eventos(resposta.text)
    nomes = [nome for nome, _ in eventos]
    assert nomes[0] == "inicio" and nomes[-2:] == ["fontes", "fim"], eventos
    por_nome = {nome: dados for nome, dados in eventos}
    por_nome["texto"] = "".join(d["texto"] for n, d in eventos if n == "token")
    return por_nome


# =====================================================================
# Jornada
# =====================================================================


def test_jornada_completa(client, emails, fila, ia):
    # ---------- Superadmin e escolas (UC-06, UC-01) ----------
    superadmin = Pessoa(
        _ok(client.post("/auth/login", json={"email": f"super{DOMINIO}", "senha": SENHA})), None
    )
    admin = _cadastrar_escola(client, superadmin, emails, "jor-a")
    admin_b = _cadastrar_escola(client, superadmin, emails, "jor-b")
    assert _ok(client.get("/auth/me", headers=admin.h()))["papel"] == "admin"

    # ---------- Disciplina e professor (UC-09, UC-08, UC-10) ----------
    disciplina = _ok(client.post("/disciplinas", json={"nome": "Algoritmos"}, headers=admin.h()), 201)
    did = disciplina["id"]
    codigo, senha_disciplina = disciplina["codigo_acesso"], disciplina["senha_acesso"]
    assert disciplina["tutor_liberado"] is False

    professor = _convidar(client, admin, emails, f"prof{DOMINIO}", "professor", "Profa. Ana")
    _ok(client.post(f"/disciplinas/{did}/professores", json={"usuario_id": professor.id}, headers=admin.h()))
    assert [d["id"] for d in _ok(client.get("/disciplinas", headers=professor.h()))] == [did]

    # ---------- Tutor sem material: salva com aviso (UC-12, RN-10) ----------
    tutor = _ok(
        client.put(
            f"/disciplinas/{did}/tutor",
            json={"nome": "Ana (IA)", "instrucoes": "Use exemplos curtos.", "nivel_ajuda": "guiado",
                  "nao_resolver_provas": True},
            headers=professor.h(),
        )
    )
    assert tutor["liberado"] is False and tutor["aviso"]

    # ---------- Área de teste antes de liberar (UC-15) ----------
    teste = _ok(client.post(f"/disciplinas/{did}/teste/conversas", headers=professor.h()), 201)
    sem_material = _perguntar(
        client, professor, f"/disciplinas/{did}/teste/conversas/{teste['id']}/mensagens", "O que e um laco for?"
    )
    assert sem_material["fim"]["sem_fonte"] is True and sem_material["fontes"]["fontes"] == []
    assert "Algoritmos" in sem_material["texto"]

    # ---------- Materiais: envio, worker e status (UC-13, UC-22, UC-14) ----------
    aula_lacos = _enviar_material(
        client, professor, did,
        _pdf(["Introducao: algoritmos sao passos.", "Laco for: o comando for repete um bloco para cada item."]),
        "lacos.pdf", "Aula 3 - Lacos",
    )
    aula_vetores = _enviar_material(
        client, professor, did, _pdf(["Vetores guardam varios valores do mesmo tipo."]),
        "vetores.pdf", "Aula 5 - Vetores",
    )
    assert aula_lacos["status"] == "pendente"
    escola_a = str(_sql("select id from escolas where slug = 'jor-a'")[0].id)
    assert fila == [
        ("processar_material", escola_a, aula_lacos["id"]),
        ("processar_material", escola_a, aula_vetores["id"]),
    ]
    for _tarefa, escola_id, material_id in fila:  # o worker, chamado direto
        rodar(processar_material({"job_try": 1}, escola_id, material_id))

    materiais = _ok(client.get(f"/disciplinas/{did}/materiais", headers=professor.h()))
    assert {m["titulo"]: (m["status"], m["paginas"]) for m in materiais} == {
        "Aula 3 - Lacos": ("pronto", 2),
        "Aula 5 - Vetores": ("pronto", 1),
    }
    assert _ok(client.get(f"/disciplinas/{did}/tutor", headers=professor.h()))["liberado"] is True

    # ---------- Aluno entra com código e senha, criando a conta (UC-24, RF-01, RF-44) ----------
    cadastro = _ok(
        client.post(
            "/auth/disciplina/cadastrar",
            json={"codigo": codigo, "senha_disciplina": senha_disciplina, "email": f"aluno{DOMINIO}",
                  "senha": SENHA, "nome": "Bruno Aluno", "aceite_termos": True},
            headers={"X-Escola-Slug": "jor-a"},
        ),
        201,
    )
    assert cadastro["disciplina_id"] == did
    aluno = Pessoa(cadastro, "jor-a")

    # ---------- Minhas disciplinas (UC-17, RF-28) ----------
    [minha] = _ok(client.get("/disciplinas", headers=aluno.h()))
    assert minha["id"] == did and minha["tutor_liberado"] is True and minha["tutor_nome"] == "Ana (IA)"
    assert minha["codigo_acesso"] is None  # código e senha só para quem gerencia

    # ---------- Conversa com streaming e fontes (UC-18, UC-19, RF-30, RF-31) ----------
    conversa = _ok(client.post(f"/disciplinas/{did}/conversas", headers=aluno.h()), 201)
    caminho = f"/disciplinas/{did}/conversas/{conversa['id']}/mensagens"
    primeira = _perguntar(client, aluno, caminho, "Como funciona o laco for?")
    [fonte] = primeira["fontes"]["fontes"]
    # O título vem de materiais.titulo e a página do worker começa em 1 (a 2ª página do PDF)
    assert fonte["titulo"] == "Aula 3 - Lacos" and fonte["pagina"] == 2 and fonte["removido"] is False
    assert fonte["material_id"] == aula_lacos["id"]
    assert primeira["fim"]["sem_fonte"] is False and primeira["texto"].endswith("[1].")
    assert "o comando for repete um bloco" in ia.prompts[-1][0]["content"]  # trecho real do PDF no prompt
    assert "Aula 5" not in ia.prompts[-1][0]["content"]  # vetores abaixo da similaridade mínima

    # Continuação (RF-42, RF-43): busca com a pergunta reescrita e herda o assunto
    ia.classificacoes.append(
        {"continuacao": True, "pergunta_reescrita": "Como o laco for funciona com uma lista?", "assunto": "outro"}
    )
    continuacao = _perguntar(client, aluno, caminho, "E se fosse com uma lista?")
    assert ia.consultas[-1] == "Como o laco for funciona com uma lista?"
    assert continuacao["fontes"]["fontes"][0]["titulo"] == "Aula 3 - Lacos"
    assert [m["role"] for m in ia.prompts[-1]] == ["system", "user", "assistant", "user"]

    # Assunto novo sem material: responde sem fonte e não chama o LLM (RN-05)
    ia.classificacoes.append(
        {"continuacao": False, "pergunta_reescrita": "Qual a capital da Franca?", "assunto": "geografia"}
    )
    chamadas_llm = len(ia.prompts)
    fora = _perguntar(client, aluno, caminho, "Qual a capital da Franca?")
    assert fora["fim"]["sem_fonte"] is True and fora["fontes"]["fontes"] == []
    assert len(ia.prompts) == chamadas_llm

    # O que o chat gravou de verdade é o que o painel lê
    gravadas = _sql(
        "select autor, pergunta_nova, assunto, fontes, tokens_entrada, tokens_saida from mensagens m"
        " join conversas c on c.id = m.conversa_id where c.id = :c order by m.id",
        c=conversa["id"],
    )
    assert [(m.autor, m.pergunta_nova, m.assunto) for m in gravadas] == [
        ("aluno", True, "lacos de repeticao"),
        ("tutor", None, None),
        ("aluno", False, "lacos de repeticao"),
        ("tutor", None, None),
        ("aluno", True, "geografia"),
        ("tutor", None, None),
    ]
    assert gravadas[-1].fontes == [] and all(m.tokens_entrada > 0 for m in gravadas if m.autor == "tutor")

    # ---------- Avaliação negativa (UC-20) ----------
    _ok(
        client.post(
            f"{caminho}/{continuacao['fim']['mensagem_id']}/avaliacao", json={"valor": -1}, headers=aluno.h()
        )
    )

    # ---------- Painel do professor sem dados do aluno (UC-16, RF-38, RF-39, RN-08, RN-15) ----------
    resposta_painel = client.get(f"/disciplinas/{did}/painel?dias=7", headers=professor.h())
    painel = _ok(resposta_painel)
    assert painel["alunos_ativos"] == 1
    assert painel["perguntas"] == 2  # a continuação não conta como pergunta
    assert painel["respostas_sem_fonte"] == 1  # a conversa de teste do professor fica fora
    assert painel["avaliacoes_negativas"] == 1 and painel["avaliacoes_positivas"] == 0
    assert sum(d["perguntas"] for d in painel["perguntas_por_dia"]) == 2
    assert {a["assunto"]: a["perguntas"] for a in painel["assuntos"]} == {"lacos de repeticao": 1, "geografia": 1}
    assert [s["pergunta"] for s in painel["sem_fonte"]] == ["Qual a capital da Franca?"]
    assert [n["pergunta"] for n in painel["avaliadas_negativamente"]] == ["E se fosse com uma lista?"]
    for proibido in (aluno.id, "Bruno Aluno", f"aluno{DOMINIO}"):
        assert proibido not in resposta_painel.text

    # ---------- Remover material: some das respostas, histórico marca (UC-14, RN-12) ----------
    assert client.delete(f"/disciplinas/{did}/materiais/{aula_lacos['id']}", headers=professor.h()).status_code == 204
    historico = _ok(client.get(caminho, headers=aluno.h()))
    fontes_antigas = [f for m in historico for f in m["fontes"]]
    assert fontes_antigas and all(f["removido"] and f["titulo"] == "Aula 3 - Lacos" for f in fontes_antigas)
    ia.classificacoes.append(
        {"continuacao": False, "pergunta_reescrita": "Como funciona o laco for?", "assunto": "lacos"}
    )
    depois = _perguntar(client, aluno, caminho, "Como funciona o laco for?")
    assert depois["fim"]["sem_fonte"] is True and depois["fontes"]["fontes"] == []
    # Ainda há material pronto (vetores): o tutor continua liberado
    assert _ok(client.get(f"/disciplinas/{did}", headers=aluno.h()))["tutor_liberado"] is True

    # ---------- Segunda escola: nada da escola A aparece (RN-01, RNF-02) ----------
    prof_b = _convidar(client, admin_b, emails, f"prof-b{DOMINIO}", "professor", "Prof B")
    material_vivo = aula_vetores["id"]
    conversa_teste = teste["id"]
    for quem in (admin_b, prof_b):
        assert _ok(client.get("/disciplinas", headers=quem.h())) == []
        for rota in (
            f"/disciplinas/{did}",
            f"/disciplinas/{did}/acesso",
            f"/disciplinas/{did}/alunos",
            f"/disciplinas/{did}/tutor",
            f"/disciplinas/{did}/painel",
            f"/disciplinas/{did}/materiais",
            f"/disciplinas/{did}/materiais/{material_vivo}",
            f"/disciplinas/{did}/materiais/{material_vivo}/download-url",
            f"/disciplinas/{did}/conversas",
            caminho,
            f"/disciplinas/{did}/teste/conversas",
            f"/disciplinas/{did}/teste/conversas/{conversa_teste}/mensagens",
        ):
            assert client.get(rota, headers=quem.h()).status_code in (403, 404), (rota, quem.slug)
    # Mutações com ids reais da escola A também são recusadas
    for metodo, rota, corpo in (
        ("post", f"/disciplinas/{did}/arquivar", None),
        ("delete", f"/disciplinas/{did}/materiais/{material_vivo}", None),
        ("put", f"/disciplinas/{did}/tutor", {"nome": "Invasor", "nivel_ajuda": "completo"}),
        ("post", f"/disciplinas/{did}/materiais/upload-url",
         {"nome_arquivo": "x.pdf", "tipo": "outro", "tamanho_bytes": 10, "content_type": PDF}),
        ("post", f"/disciplinas/{did}/teste/conversas", None),
        ("post", f"{caminho}", {"conteudo": "oi"}),
    ):
        resposta = client.request(metodo.upper(), rota, json=corpo, headers=prof_b.h())
        assert resposta.status_code in (403, 404), (metodo, rota, resposta.text)
    # Token da escola A com o slug da escola B: recusado antes de qualquer dado
    assert client.get("/disciplinas", headers=aluno.h("jor-b")).status_code == 403
    # Entrar na disciplina da escola A pelo subdomínio da escola B não acha o código
    entrada = client.post(
        "/auth/disciplina/cadastrar",
        json={"codigo": codigo, "senha_disciplina": senha_disciplina, "email": f"intruso{DOMINIO}",
              "senha": SENHA, "nome": "Intruso", "aceite_termos": True},
        headers={"X-Escola-Slug": "jor-b"},
    )
    assert entrada.status_code in (400, 401, 404), entrada.text
    assert _ok(client.get(f"/disciplinas/{did}/materiais", headers=professor.h()))[0]["id"] == material_vivo

    # ---------- Uso por escola para o superadmin (RNF-11) ----------
    uso = {e["slug"]: e for e in _ok(client.get("/superadmin/uso", headers=superadmin.h()))["escolas"]}
    assert uso["jor-a"]["alunos_ativos"] == 1 and uso["jor-a"]["tokens_entrada"] > 0
    assert uso["jor-b"]["tokens_entrada"] == 0 and uso["jor-b"]["alunos_ativos"] == 0

    # ---------- Arquivar: aluno lê o histórico, mas não pergunta (RN-11) ----------
    _ok(client.post(f"/disciplinas/{did}/arquivar", headers=admin.h()))
    recusada = client.post(caminho, json={"conteudo": "Mais uma?"}, headers=aluno.h())
    assert recusada.status_code == 409 and recusada.json()["code"] == "DISCIPLINA_ARQUIVADA"
    assert len(_ok(client.get(caminho, headers=aluno.h()))) == 8
    assert client.post(f"/disciplinas/{did}/conversas", headers=aluno.h()).status_code == 409
    nao_avalia = client.post(f"{caminho}/{primeira['fim']['mensagem_id']}/avaliacao", json={"valor": 1},
                             headers=aluno.h())
    assert nao_avalia.status_code == 409
