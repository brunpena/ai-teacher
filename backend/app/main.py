from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.exceptions import register_exception_handlers
from app.core.observability import configurar_logs, configurar_middlewares, configurar_sentry
from app.core.rate_limit import configurar_rate_limit
from app.core.redis import fechar_conexoes
from app.modules.auth.controller import router as auth_router
from app.modules.chat.controller import router as chat_router
from app.modules.disciplinas.controller import router as disciplinas_router
from app.modules.escolas.controller import router as escolas_router
from app.modules.estatisticas.controller import router as estatisticas_router
from app.modules.materiais.controller import router as materiais_router
from app.modules.superadmin.controller import router as superadmin_router
from app.modules.superadmin.service import garantir_superadmin_do_env

configurar_logs()
configurar_sentry()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await garantir_superadmin_do_env()
    yield
    await fechar_conexoes()


app = FastAPI(title="Professor IA", lifespan=lifespan)

register_exception_handlers(app)
configurar_rate_limit(app)
configurar_middlewares(app)

# Routers dos módulos (app/modules/<modulo>/controller.py).
# Padrão completo em docs/arquitetura/backend.md
app.include_router(auth_router)
app.include_router(chat_router)
app.include_router(disciplinas_router)
app.include_router(escolas_router)
app.include_router(estatisticas_router)
app.include_router(materiais_router)
app.include_router(superadmin_router)


@app.get("/health")
def health():
    return {"status": "ok"}
