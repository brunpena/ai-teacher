"""Worker do arq: o mesmo código da API rodando como outro processo.

    arq app.worker.WorkerSettings

As tarefas ficam no `tasks.py` de cada módulo (ex.: app/modules/materiais/tasks.py)
e são registradas em `functions`. A API enfileira com `core.redis.enfileirar("nome")`.
Tarefas periódicas entram em `cron_jobs`, com horário no fuso de `FUSO_LIMITE_DIARIO`.
"""

import asyncio
import logging
import sys
from typing import Any
from zoneinfo import ZoneInfo

from arq import cron
from arq.worker import func

from app.config import get_limits
from app.core.email import enviar_email
from app.core.observability import configurar_logs, configurar_sentry
from app.core.redis import redis_settings
from app.modules.chat.tasks import apagar_conversas_vencidas
from app.modules.materiais.tasks import processar_material

if sys.platform == "win32":
    # O psycopg assíncrono não roda no ProactorEventLoop, o padrão do Windows. O arq cria o
    # Worker com o loop atual (asyncio.get_event_loop), então deixamos um SelectorEventLoop
    # pronto antes. Sem isso, toda tarefa que usa o banco falha no Windows. No Linux nada muda.
    asyncio.set_event_loop(asyncio.SelectorEventLoop())


async def ping(_ctx: dict[str, Any]) -> str:
    """Tarefa de diagnóstico: confirma que API, Redis e worker estão conectados."""
    return "pong"


async def startup(_ctx: dict[str, Any]) -> None:
    configurar_logs()
    # O arq já tem o próprio handler; sem isso cada linha sairia duplicada
    logging.getLogger("arq").propagate = False
    configurar_sentry()


class WorkerSettings:
    functions = [
        ping,
        enviar_email,
        # A primeira execução mais MAX_TENTATIVAS_PROCESSAMENTO novas tentativas (UC-22)
        func(processar_material, max_tries=get_limits().max_tentativas_processamento + 1),
    ]
    # RN-17: uma vez por dia, de madrugada (horário de Brasília)
    cron_jobs = [cron(apagar_conversas_vencidas, hour={3}, minute={0}, run_at_startup=False)]
    timezone = ZoneInfo(get_limits().fuso_limite_diario)
    on_startup = startup
    redis_settings = redis_settings()
    max_jobs = 4
    job_timeout = 15 * 60  # um material grande pode levar minutos
    max_tries = 3
