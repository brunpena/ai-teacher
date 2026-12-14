"""Painel da disciplina (UC-16, RF-38, RF-39, RN-08, RN-15) e uso por escola (RNF-11).

Período: os últimos `dias` dias corridos no fuso de `FUSO_LIMITE_DIARIO`,
contando hoje. Com `dias=7`, de 6 dias atrás à 00h até agora.
"""

import uuid
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_limits
from app.core.tenancy import Tenant
from app.modules.disciplinas.service import DisciplinaService
from app.modules.estatisticas.policies import garantir_periodo_permitido
from app.modules.estatisticas.repository import EstatisticaRepository
from app.modules.estatisticas.schemas import (
    AssuntoPerguntado,
    PainelDisciplina,
    PerguntaSemFonte,
    PerguntasNoDia,
    RespostaAvaliadaNegativamente,
    UsoDaEscola,
    UsoPorEscola,
)


def periodo(dias: int, fuso: str, agora: datetime | None = None) -> tuple[list[date], datetime]:
    """Os dias do período (do mais antigo a hoje) e o instante em que ele começa."""
    zona = ZoneInfo(fuso)
    hoje = (agora or datetime.now(zona)).astimezone(zona).date()
    datas = [hoje - timedelta(days=dias - 1 - i) for i in range(dias)]
    return datas, datetime.combine(datas[0], time.min, tzinfo=zona)


class EstatisticaService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = EstatisticaRepository(db)

    async def painel(self, tenant: Tenant, disciplina_id: uuid.UUID, dias: int | None) -> PainelDisciplina:
        limits = get_limits()
        dias = dias if dias is not None else min(limits.periodos_painel_dias)
        garantir_periodo_permitido(dias, limits.periodos_painel_dias)
        # Admin da escola ou professor atribuído (RN-03); outra escola dá 404
        disciplina = await DisciplinaService(self.db).obter_para_gerenciar(tenant, disciplina_id)

        datas, inicio = periodo(dias, limits.fuso_limite_diario)
        escola_id, limite = tenant.escola_id, limits.max_itens_painel
        resumo = await self.repository.resumo(escola_id, disciplina.id, inicio)
        por_dia = await self.repository.perguntas_por_dia(
            escola_id, disciplina.id, inicio, limits.fuso_limite_diario
        )
        assuntos = await self.repository.assuntos(escola_id, disciplina.id, inicio, limite)
        sem_fonte = await self.repository.sem_fonte(escola_id, disciplina.id, inicio, limite)
        negativas = await self.repository.avaliadas_negativamente(escola_id, disciplina.id, inicio, limite)

        return PainelDisciplina(
            dias=dias,
            desde=datas[0],
            ate=datas[-1],
            alunos_ativos=resumo.alunos_ativos,
            perguntas=resumo.perguntas,
            respostas_sem_fonte=resumo.respostas_sem_fonte,
            avaliacoes_positivas=resumo.avaliacoes_positivas,
            avaliacoes_negativas=resumo.avaliacoes_negativas,
            # Todos os dias do período, inclusive os sem pergunta
            perguntas_por_dia=[PerguntasNoDia(data=d, perguntas=por_dia.get(d, 0)) for d in datas],
            assuntos=[AssuntoPerguntado(assunto=a.assunto, perguntas=a.perguntas) for a in assuntos],
            sem_fonte=[PerguntaSemFonte.model_validate(linha, from_attributes=True) for linha in sem_fonte],
            avaliadas_negativamente=[
                RespostaAvaliadaNegativamente.model_validate(linha, from_attributes=True) for linha in negativas
            ],
        )

    async def uso_por_escola(self, dias: int | None) -> UsoPorEscola:
        """RNF-11. Chamado pelo superadmin, com a sessão que ignora o RLS. Sem `dias`, o maior período."""
        limits = get_limits()
        dias = dias if dias is not None else max(limits.periodos_painel_dias)
        garantir_periodo_permitido(dias, limits.periodos_painel_dias)
        datas, inicio = periodo(dias, limits.fuso_limite_diario)
        escolas = []
        for linha in await self.repository.uso_por_escola(inicio):
            total = linha.tokens_entrada + linha.tokens_saida
            escolas.append(
                UsoDaEscola(
                    escola_id=linha.escola_id,
                    nome=linha.nome,
                    slug=linha.slug,
                    tokens_entrada=linha.tokens_entrada,
                    tokens_saida=linha.tokens_saida,
                    alunos_ativos=linha.alunos_ativos,
                    tokens_por_aluno_ativo=round(total / linha.alunos_ativos) if linha.alunos_ativos else None,
                )
            )
        return UsoPorEscola(dias=dias, desde=datas[0], ate=datas[-1], escolas=escolas)
