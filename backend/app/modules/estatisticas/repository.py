"""Consultas agregadas sobre `conversas` e `mensagens` (só leitura).

Regras de todas as consultas:
- Conversa de teste do professor (UC-15) nunca entra.
- "Pergunta" é mensagem do aluno que não é continuação (`pergunta_nova is not false`, RN-15).
- Nada de identificador do aluno sai daqui (RN-08): só textos, datas e contagens.

O painel roda sob RLS (escola ativa) e ainda filtra por escola e disciplina.
O uso por escola (`uso_por_escola`) atravessa escolas: só na sessão do superadmin.
"""

import uuid
from datetime import date, datetime

from sqlalchemy import Row, and_, distinct, func, select, true
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from app.modules.chat.models import Conversa, Mensagem
from app.modules.escolas.models import Escola

_E_PERGUNTA = and_(Mensagem.autor == "aluno", Mensagem.pergunta_nova.is_not(False))
_SEM_FONTE = and_(Mensagem.autor == "tutor", func.jsonb_array_length(Mensagem.fontes) == 0)


class EstatisticaRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    @staticmethod
    def _da_disciplina(consulta, escola_id: uuid.UUID, disciplina_id: uuid.UUID, inicio: datetime):
        return consulta.join(Conversa, Conversa.id == Mensagem.conversa_id).where(
            Conversa.escola_id == escola_id,
            Conversa.disciplina_id == disciplina_id,
            Conversa.teste.is_(False),
            Mensagem.criado_em >= inicio,
        )

    async def resumo(self, escola_id: uuid.UUID, disciplina_id: uuid.UUID, inicio: datetime) -> Row:
        consulta = select(
            func.count(distinct(Conversa.aluno_id)).filter(Mensagem.autor == "aluno").label("alunos_ativos"),
            func.count().filter(_E_PERGUNTA).label("perguntas"),
            func.count().filter(_SEM_FONTE).label("respostas_sem_fonte"),
            func.count().filter(Mensagem.avaliacao == 1).label("avaliacoes_positivas"),
            func.count().filter(Mensagem.avaliacao == -1).label("avaliacoes_negativas"),
        ).select_from(Mensagem)
        return (await self.db.execute(self._da_disciplina(consulta, escola_id, disciplina_id, inicio))).one()

    async def perguntas_por_dia(
        self, escola_id: uuid.UUID, disciplina_id: uuid.UUID, inicio: datetime, fuso: str
    ) -> dict[date, int]:
        dia = func.date(func.timezone(fuso, Mensagem.criado_em)).label("dia")
        consulta = select(dia, func.count()).select_from(Mensagem).where(_E_PERGUNTA).group_by(dia)
        linhas = await self.db.execute(self._da_disciplina(consulta, escola_id, disciplina_id, inicio))
        return {linha[0]: linha[1] for linha in linhas}

    async def assuntos(
        self, escola_id: uuid.UUID, disciplina_id: uuid.UUID, inicio: datetime, limite: int
    ) -> list[Row]:
        """Só perguntas novas contam; a continuação já herda o assunto da original (RN-15)."""
        total = func.count().label("perguntas")
        consulta = (
            select(Mensagem.assunto, total)
            .select_from(Mensagem)
            .where(_E_PERGUNTA, Mensagem.assunto.is_not(None), Mensagem.assunto != "")
            .group_by(Mensagem.assunto)
            .order_by(total.desc(), Mensagem.assunto)
            .limit(limite)
        )
        return list(await self.db.execute(self._da_disciplina(consulta, escola_id, disciplina_id, inicio)))

    @staticmethod
    def _pergunta_respondida():
        """A última mensagem do aluno antes da resposta, na mesma conversa (lateral)."""
        pergunta = aliased(Mensagem)
        return (
            select(
                pergunta.conteudo.label("pergunta"),
                pergunta.pergunta_reescrita.label("pergunta_reescrita"),
                pergunta.assunto.label("assunto"),
            )
            .where(
                pergunta.conversa_id == Mensagem.conversa_id,
                pergunta.autor == "aluno",
                pergunta.id < Mensagem.id,
            )
            .order_by(pergunta.id.desc())
            .limit(1)
            .lateral("pergunta")
        )

    async def sem_fonte(
        self, escola_id: uuid.UUID, disciplina_id: uuid.UUID, inicio: datetime, limite: int
    ) -> list[Row]:
        pergunta = self._pergunta_respondida()
        consulta = (
            select(
                pergunta.c.pergunta,
                pergunta.c.pergunta_reescrita,
                pergunta.c.assunto,
                Mensagem.criado_em.label("data"),
            )
            .select_from(Mensagem)
            .join(pergunta, true())
            .where(_SEM_FONTE)
            .order_by(Mensagem.criado_em.desc(), Mensagem.id.desc())
            .limit(limite)
        )
        return list(await self.db.execute(self._da_disciplina(consulta, escola_id, disciplina_id, inicio)))

    async def avaliadas_negativamente(
        self, escola_id: uuid.UUID, disciplina_id: uuid.UUID, inicio: datetime, limite: int
    ) -> list[Row]:
        pergunta = self._pergunta_respondida()
        consulta = (
            select(
                pergunta.c.pergunta,
                Mensagem.conteudo.label("resposta"),
                Mensagem.criado_em.label("data"),
            )
            .select_from(Mensagem)
            .outerjoin(pergunta, true())
            .where(Mensagem.autor == "tutor", Mensagem.avaliacao == -1)
            .order_by(Mensagem.criado_em.desc(), Mensagem.id.desc())
            .limit(limite)
        )
        return list(await self.db.execute(self._da_disciplina(consulta, escola_id, disciplina_id, inicio)))

    async def uso_por_escola(self, inicio: datetime) -> list[Row]:
        """Tokens e alunos ativos de cada escola (RNF-11). Atravessa escolas: sessão do superadmin."""
        uso = (
            select(
                Conversa.escola_id.label("escola_id"),
                func.coalesce(func.sum(Mensagem.tokens_entrada), 0).label("tokens_entrada"),
                func.coalesce(func.sum(Mensagem.tokens_saida), 0).label("tokens_saida"),
                func.count(distinct(Conversa.aluno_id)).filter(Mensagem.autor == "aluno").label("alunos_ativos"),
            )
            .select_from(Mensagem)
            .join(Conversa, Conversa.id == Mensagem.conversa_id)
            .where(Conversa.teste.is_(False), Mensagem.criado_em >= inicio)
            .group_by(Conversa.escola_id)
            .subquery()
        )
        tokens_entrada = func.coalesce(uso.c.tokens_entrada, 0)
        tokens_saida = func.coalesce(uso.c.tokens_saida, 0)
        consulta = (
            select(
                Escola.id.label("escola_id"),
                Escola.nome,
                Escola.slug,
                tokens_entrada.label("tokens_entrada"),
                tokens_saida.label("tokens_saida"),
                func.coalesce(uso.c.alunos_ativos, 0).label("alunos_ativos"),
            )
            .outerjoin(uso, uso.c.escola_id == Escola.id)
            .order_by((tokens_entrada + tokens_saida).desc(), Escola.nome)
        )
        return list(await self.db.execute(consulta))
