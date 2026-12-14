"""Tarefas do worker do módulo chat.

`apagar_conversas_vencidas` (RN-17): uma vez por dia (cron em app/worker.py),
apaga as conversas, com as mensagens em cascata, das disciplinas arquivadas há
mais de `RETENCAO_CONVERSAS_DIAS`. Vale para todas as escolas, por isso usa a
sessão sem RLS (regra 4 do backend.md: tarefa que atravessa escolas).

Os números do painel vêm das próprias mensagens. Como o painel só olha os
últimos `PERIODOS_PAINEL_DIAS` e uma disciplina arquivada não recebe mensagem
nova, o que é apagado aqui já está fora de qualquer período do painel.
"""

import logging
import uuid
from collections import Counter
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_limits
from app.database.session import get_admin_sessionmaker
from app.modules.chat.models import Conversa
from app.modules.disciplinas.service import DisciplinaService

logger = logging.getLogger(__name__)


async def _apagar_conversas_das_disciplinas(db: AsyncSession, disciplina_ids: list[uuid.UUID]) -> Counter:
    """Apaga as conversas (mensagens em cascata) e devolve quantas por escola. Sem commit."""
    escolas = await db.scalars(
        delete(Conversa).where(Conversa.disciplina_id.in_(disciplina_ids)).returning(Conversa.escola_id)
    )
    return Counter(escolas)


async def apagar_conversas_vencidas(_ctx: dict[str, Any], agora: datetime | None = None) -> dict[str, int]:
    """RN-17. Devolve {escola_id: conversas apagadas} (também vai para o log)."""
    corte = (agora or datetime.now(UTC)) - timedelta(days=get_limits().retencao_conversas_dias)
    async with get_admin_sessionmaker()() as db:
        # Sessão sem RLS: lista as arquivadas de todas as escolas
        disciplinas = await DisciplinaService(db).listar_arquivadas_antes(corte)
        if not disciplinas:
            logger.info("Retenção: nenhuma disciplina arquivada antes de %s", corte.isoformat())
            return {}
        por_escola = await _apagar_conversas_das_disciplinas(db, [d.id for d in disciplinas])
        await db.commit()

    for escola_id, total in sorted(por_escola.items(), key=lambda item: str(item[0])):
        logger.info("Retenção: %s conversas apagadas na escola %s (RN-17)", total, escola_id)
    logger.info(
        "Retenção: %s conversas apagadas em %s disciplinas arquivadas antes de %s",
        sum(por_escola.values()),
        len(disciplinas),
        corte.isoformat(),
    )
    return {str(escola_id): total for escola_id, total in por_escola.items()}
