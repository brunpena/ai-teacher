"""Limites do sistema (RNF-16): único lugar com limites numéricos, prazos e tentativas.

Cada valor tem um padrão e pode ser trocado por variável de ambiente com o
mesmo nome em maiúsculas (ex.: `MSGS_POR_ALUNO_DIA=80`), sem mudar código.
A tabela completa está em docs/UC e TR/Casos de uso e requisitos obrigatórios.md.

Nenhum limite fixo fora deste arquivo: ao precisar de um novo, acrescente aqui.
"""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.config.settings import BACKEND_DIR


class Limits(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
    )

    # ---------- Materiais (RN-13) ----------
    max_upload_mb: int = Field(default=50, gt=0)
    max_paginas_por_arquivo: int = Field(default=500, gt=0)
    max_arquivos_por_disciplina: int = Field(default=100, gt=0)
    tipos_aceitos: list[str] = ["pdf", "txt", "md"]
    max_tentativas_processamento: int = Field(default=3, ge=0)
    # Falha temporária no processamento: espera 1x, 2x, 3x este valor antes de tentar de novo
    espera_reprocessamento_segundos: int = Field(default=30, ge=0)
    # URL pré-assinada para o navegador enviar o arquivo direto ao storage
    validade_url_upload_minutos: int = Field(default=15, gt=0)
    # Trechos do material (UC-22)
    tamanho_trecho_tokens: int = Field(default=800, gt=0)
    sobreposicao_trecho_tokens: int = Field(default=100, ge=0)

    # ---------- Chat (RN-07) ----------
    # Padrão por escola; a coluna escolas.limite_msgs_aluno_dia ajusta cada uma
    msgs_por_aluno_dia: int = Field(default=50, gt=0)
    max_caracteres_mensagem: int = Field(default=4000, gt=0)
    # Fuso da meia-noite em que o contador diário zera (RN-07: horário de Brasília)
    fuso_limite_diario: str = "America/Sao_Paulo"
    # Busca no material (RN-04, RN-05): top-k e similaridade mínima para um trecho contar como fonte
    trechos_por_resposta: int = Field(default=6, gt=0)
    similaridade_minima: float = Field(default=0.35, ge=0, le=1)
    # Arquivo aberto ao lado do chat (UC-27): trechos extras buscados só nele e a similaridade
    # mínima deles, menor porque "como faço a questão 3?" se parece pouco com o enunciado
    trechos_arquivo_aberto_por_resposta: int = Field(default=3, ge=0)
    similaridade_minima_arquivo_aberto: float = Field(default=0.2, ge=0, le=1)
    # Últimas mensagens da conversa usadas no prompt e na reescrita da pergunta (RF-43)
    mensagens_historico_prompt: int = Field(default=10, ge=0)
    max_tokens_resposta: int = Field(default=1500, gt=0)
    # Chamada curta que classifica a mensagem (continuação ou assunto novo) e reescreve a pergunta (RF-42, RF-43)
    max_tokens_reescrita: int = Field(default=300, gt=0)
    # Título da conversa (a primeira pergunta, cortada) e rótulo de assunto de reserva
    max_caracteres_titulo_conversa: int = Field(default=80, gt=0)
    # Checagem de escopo (UC-18 "fora do tema", RN-04): chamada curta, em paralelo com a busca
    max_tokens_checagem_escopo: int = Field(default=200, gt=0)
    # Vazamento do prompt: resposta que copia esta quantidade de palavras seguidas das regras
    # ou das instruções do professor é cortada no meio do stream e trocada pela recusa
    palavras_seguidas_vazamento: int = Field(default=10, ge=6)
    # Uma resposta por conversa de cada vez: segura "tentar de novo" em paralelo, que geraria
    # respostas sem contar no limite diário. Expira sozinha se o stream morrer no meio
    trava_resposta_segundos: int = Field(default=180, gt=0)

    # ---------- Tutor (UC-12) ----------
    max_caracteres_instrucoes_tutor: int = Field(default=4000, gt=0)

    # ---------- Painel da disciplina (UC-16) ----------
    periodos_painel_dias: list[int] = [7, 30]
    max_itens_painel: int = Field(default=50, gt=0)  # assuntos, perguntas sem fonte, negativas

    # ---------- Acesso (RNF-03, RN-16) ----------
    tentativas_login_por_minuto: int = Field(default=5, gt=0)
    tentativas_codigo_por_minuto: int = Field(default=5, gt=0)
    senha_min_caracteres: int = Field(default=8, gt=0)  # cadastro por convite ou código (RF-01)
    # Senha de acesso da disciplina: tamanho da gerada e mínimo da definida pelo professor (RF-15)
    senha_disciplina_caracteres: int = Field(default=6, gt=0)
    janela_tentativas_segundos: int = Field(default=60, gt=0)  # o "por minuto" acima
    # E-mails de uma lista colada no convite do admin (RF-11)
    max_convites_por_envio: int = Field(default=200, gt=0)
    # Pedidos de e-mail de conta (recuperar senha, reenviar verificação) por e-mail e IP
    # dentro da janela abaixo: segura o envio em massa para a caixa de alguém (RF-04, RF-05)
    pedidos_email_conta: int = Field(default=5, gt=0)
    janela_pedidos_email_segundos: int = Field(default=3600, gt=0)

    # ---------- Prazos ----------
    access_token_expire_minutes: int = Field(default=15, gt=0)
    refresh_token_expire_days: int = Field(default=7, gt=0)
    # Refresh token já trocado que chega de novo dentro deste prazo é tratado como
    # corrida entre abas (só recusa). Depois dele, como roubo: revoga todas as sessões.
    refresh_reuso_tolerancia_segundos: int = Field(default=30, ge=0)
    validade_convite_dias: int = Field(default=7, gt=0)  # RN-09
    validade_recuperacao_senha_minutos: int = Field(default=60, gt=0)  # RF-04
    validade_verificacao_email_horas: int = Field(default=48, gt=0)  # RF-05
    retencao_conversas_dias: int = Field(default=180, gt=0)  # RN-17
    # Falha temporária no SMTP: espera 1x, 2x, 3x este valor antes de tentar de novo
    espera_reenvio_email_segundos: int = Field(default=60, ge=0)


@lru_cache
def get_limits() -> Limits:
    return Limits()
