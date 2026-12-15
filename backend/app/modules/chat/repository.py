"""Conversas, mensagens e a busca vetorial nos trechos do material.

Tudo sob RLS. A busca vetorial é do chat (tabela de módulos do backend.md): lê
`chunks` e `materiais` e filtra **também** por `escola_id` e `disciplina_id` na
consulta (camada de aplicação do isolamento, RN-01 e RN-04), além do RLS.
"""

import uuid
from collections import Counter
from dataclasses import dataclass

from sqlalchemy import Text, case, delete, func, select, text, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chat.models import Conversa, Mensagem
from app.modules.materiais.models import Chunk, Material


@dataclass(frozen=True)
class TrechoEncontrado:
    chunk_id: int
    material_id: uuid.UUID
    titulo: str
    tipo: str
    pagina: int | None
    conteudo: str
    similaridade: float


class ChatRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # ---------- Conversas ----------

    async def obter_conversa(self, conversa_id: uuid.UUID) -> Conversa | None:
        return await self.db.get(Conversa, conversa_id)

    async def listar_conversas(
        self, disciplina_id: uuid.UUID, dono_id: uuid.UUID, teste: bool, material_id: uuid.UUID | None = None
    ) -> list[Conversa]:
        consulta = select(Conversa).where(
            Conversa.disciplina_id == disciplina_id,
            Conversa.aluno_id == dono_id,
            Conversa.teste.is_(teste),
        )
        if material_id is not None:
            consulta = consulta.where(Conversa.material_id == material_id)
        resultado = await self.db.scalars(
            consulta.order_by(Conversa.atualizado_em.desc(), Conversa.criado_em.desc())
        )
        return list(resultado)

    async def adicionar(self, objeto: Conversa | Mensagem) -> None:
        self.db.add(objeto)
        await self.db.flush()
        await self.db.refresh(objeto)

    async def tocar_conversa(self, conversa_id: uuid.UUID, titulo: str | None = None) -> None:
        valores: dict = {"atualizado_em": func.now()}
        if titulo is not None:
            valores["titulo"] = titulo
        await self.db.execute(update(Conversa).where(Conversa.id == conversa_id).values(**valores))

    async def apagar_conversas_das_disciplinas(self, disciplina_ids: list[uuid.UUID]) -> Counter:
        """Apaga as conversas (mensagens em cascata) das disciplinas e devolve quantas por escola.

        Usado pela retenção (RN-17) com a sessão sem RLS. Sem commit.
        """
        if not disciplina_ids:
            return Counter()
        escolas = await self.db.scalars(
            delete(Conversa).where(Conversa.disciplina_id.in_(disciplina_ids)).returning(Conversa.escola_id)
        )
        return Counter(escolas)

    # ---------- Mensagens ----------

    async def obter_mensagem(self, mensagem_id: int) -> Mensagem | None:
        return await self.db.get(Mensagem, mensagem_id)

    async def listar_mensagens(self, conversa_id: uuid.UUID) -> list[Mensagem]:
        resultado = await self.db.scalars(
            select(Mensagem).where(Mensagem.conversa_id == conversa_id).order_by(Mensagem.id)
        )
        return list(resultado)

    async def ultimas_mensagens(
        self, conversa_id: uuid.UUID, limite: int, antes_de: int | None = None
    ) -> list[Mensagem]:
        """As `limite` mensagens mais recentes (antes de `antes_de`, se dado), em ordem cronológica."""
        consulta = select(Mensagem).where(Mensagem.conversa_id == conversa_id)
        if antes_de is not None:
            consulta = consulta.where(Mensagem.id < antes_de)
        resultado = await self.db.scalars(consulta.order_by(Mensagem.id.desc()).limit(limite))
        return list(reversed(list(resultado)))

    async def ultima_mensagem(self, conversa_id: uuid.UUID) -> Mensagem | None:
        return await self.db.scalar(
            select(Mensagem).where(Mensagem.conversa_id == conversa_id).order_by(Mensagem.id.desc()).limit(1)
        )

    async def classificar_mensagem(
        self, mensagem_id: int, pergunta_nova: bool, pergunta_reescrita: str, assunto: str | None
    ) -> None:
        await self.db.execute(
            update(Mensagem)
            .where(Mensagem.id == mensagem_id)
            .values(pergunta_nova=pergunta_nova, pergunta_reescrita=pergunta_reescrita, assunto=assunto)
        )

    async def definir_assunto(self, mensagem_id: int, assunto: str) -> None:
        await self.db.execute(update(Mensagem).where(Mensagem.id == mensagem_id).values(assunto=assunto))

    async def avaliar(self, mensagem_id: int, valor: int) -> None:
        await self.db.execute(update(Mensagem).where(Mensagem.id == mensagem_id).values(avaliacao=valor))

    # ---------- Material (só leitura) ----------

    async def buscar_trechos(
        self,
        escola_id: uuid.UUID,
        disciplina_id: uuid.UUID,
        vetor: list[float],
        limite: int,
        material_id: uuid.UUID | None = None,
    ) -> list[TrechoEncontrado]:
        """Trechos mais próximos da pergunta (distância de cosseno), só de materiais prontos
        da disciplina e ligados ao tutor (RN-18). Com `material_id`, só daquele arquivo (o que
        o aluno está vendo, UC-27). Similaridade = 1 - distância; o corte mínimo fica no service.

        O tipo devolvido é o efetivo para a RN-06 (RN-20): arquivo em "Provas antigas" conta
        como prova e arquivo em "Listas" como lista, qualquer que seja o tipo escolhido."""
        # Com filtro por disciplina, o índice HNSW precisa continuar a varredura até achar
        # `limite` linhas que passem no filtro (pgvector >= 0.8); sem isso pode voltar vazio
        await self.db.execute(text("set local hnsw.iterative_scan = strict_order"))
        distancia = Chunk.embedding.cosine_distance(vetor)
        tipo_efetivo = case(
            (Material.em_provas_antigas.is_(True), "prova"),
            (Material.em_listas.is_(True), "lista"),
            else_=Material.tipo.cast(Text),
        )
        filtros = [
            Chunk.escola_id == escola_id,
            Chunk.disciplina_id == disciplina_id,
            Material.escola_id == escola_id,
            Material.disciplina_id == disciplina_id,
            Material.status == "pronto",
            Material.no_tutor.is_(True),
        ]
        if material_id is not None:
            filtros += [Chunk.material_id == material_id, Material.id == material_id]
        linhas = await self.db.execute(
            select(
                Chunk.id,
                Chunk.material_id,
                Material.titulo,
                tipo_efetivo.label("tipo"),
                Chunk.pagina,
                Chunk.conteudo,
                (1 - distancia).label("similaridade"),
            )
            .join(Material, Material.id == Chunk.material_id)
            .where(*filtros)
            .order_by(distancia)
            .limit(limite)
        )
        return [
            TrechoEncontrado(
                chunk_id=linha.id,
                material_id=linha.material_id,
                titulo=linha.titulo,
                tipo=linha.tipo,
                pagina=linha.pagina,
                conteudo=linha.conteudo,
                similaridade=float(linha.similaridade),
            )
            for linha in linhas
        ]
