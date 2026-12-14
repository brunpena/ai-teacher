"""Worker do arq: o loop que ele usa consegue falar com o banco.

No Windows o loop padrão é o Proactor, e o psycopg assíncrono não roda nele: toda tarefa
que abre sessão do banco (processar_material, retenção) falhava com InterfaceError e o
material ficava "pendente" para sempre. Roda num processo novo, como o `arq` faria.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest
from apoio import banco_disponivel

pytestmark = pytest.mark.skipif(not banco_disponivel(), reason="Postgres com a migration não disponível")

CODIGO = """
from sqlalchemy import text
from arq.worker import create_worker

from app.database.session import get_admin_sessionmaker
from app.worker import WorkerSettings


async def consultar():
    async with get_admin_sessionmaker()() as s:
        return (await s.execute(text("select 1"))).scalar_one()


worker = create_worker(WorkerSettings)
print("loop", type(worker.loop).__name__)
print("banco", worker.loop.run_until_complete(consultar()))
worker.loop.close()
"""


def test_loop_do_worker_acessa_o_banco():
    resultado = subprocess.run(
        [sys.executable, "-c", CODIGO],
        cwd=Path(__file__).resolve().parents[1],
        env=os.environ.copy(),
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert resultado.returncode == 0, resultado.stderr[-2000:]
    assert "banco 1" in resultado.stdout
    if sys.platform == "win32":
        assert "loop SelectorEventLoop" in resultado.stdout or "loop _WindowsSelectorEventLoop" in resultado.stdout
