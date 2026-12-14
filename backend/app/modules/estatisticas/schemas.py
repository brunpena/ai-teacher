"""Saída do painel da disciplina (UC-16) e do uso por escola (RNF-11).

RN-08: nenhum schema do painel tem nome, e-mail, id do aluno, id da conversa
ou da mensagem. Só textos de perguntas e respostas, datas e números agregados.
"""

import uuid
from datetime import date, datetime

from pydantic import BaseModel


class PerguntasNoDia(BaseModel):
    data: date  # dia no fuso de FUSO_LIMITE_DIARIO
    perguntas: int


class AssuntoPerguntado(BaseModel):
    assunto: str
    perguntas: int


class PerguntaSemFonte(BaseModel):
    pergunta: str
    # Pergunta completa usada na busca (RF-43), útil quando a original era uma continuação
    pergunta_reescrita: str | None
    assunto: str | None
    data: datetime


class RespostaAvaliadaNegativamente(BaseModel):
    pergunta: str | None
    resposta: str
    data: datetime


class PainelDisciplina(BaseModel):
    dias: int
    desde: date
    ate: date
    alunos_ativos: int
    perguntas: int
    respostas_sem_fonte: int
    avaliacoes_positivas: int
    avaliacoes_negativas: int
    perguntas_por_dia: list[PerguntasNoDia]
    assuntos: list[AssuntoPerguntado]
    sem_fonte: list[PerguntaSemFonte]
    avaliadas_negativamente: list[RespostaAvaliadaNegativamente]


class UsoDaEscola(BaseModel):
    escola_id: uuid.UUID
    nome: str
    slug: str
    tokens_entrada: int
    tokens_saida: int
    alunos_ativos: int
    # (entrada + saída) / alunos ativos; nulo quando não houve aluno ativo
    tokens_por_aluno_ativo: int | None


class UsoPorEscola(BaseModel):
    dias: int
    desde: date
    ate: date
    escolas: list[UsoDaEscola]
