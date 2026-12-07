"""Logs em JSON com request_id, Sentry e proteção do header interno."""

import hmac
import json
import logging
import time
import uuid
from contextvars import ContextVar

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config import get_settings

request_id_var: ContextVar[str | None] = ContextVar("request_id", default=None)

logger = logging.getLogger("app")


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        dados = {
            "ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
            "request_id": request_id_var.get(),
        }
        for campo in ("method", "path", "status", "duration_ms"):
            if hasattr(record, campo):
                dados[campo] = getattr(record, campo)
        if record.exc_info:
            dados["exc"] = self.formatException(record.exc_info)
        return json.dumps(dados, ensure_ascii=False)


def configurar_logs() -> None:
    settings = get_settings()
    handler = logging.StreamHandler()
    if settings.environment == "production":
        handler.setFormatter(JsonFormatter())
    else:
        handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
    raiz = logging.getLogger()
    raiz.handlers = [handler]
    raiz.setLevel(settings.log_level)


def configurar_sentry() -> None:
    settings = get_settings()
    if not settings.sentry_dsn:
        return
    import sentry_sdk

    sentry_sdk.init(
        dsn=settings.sentry_dsn,
        environment=settings.environment,
        traces_sample_rate=0.1,
        send_default_pii=False,
    )


def configurar_middlewares(app: FastAPI) -> None:
    settings = get_settings()

    @app.middleware("http")
    async def request_context(request: Request, call_next):
        request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex
        token = request_id_var.set(request_id)
        inicio = time.perf_counter()
        try:
            # Em produção só o servidor do SvelteKit conhece a chave interna
            if (
                settings.internal_key
                and request.url.path != "/health"
                and not hmac.compare_digest(
                    request.headers.get("X-Internal-Key", ""), settings.internal_key
                )
            ):
                response = JSONResponse(
                    status_code=401,
                    content={"code": "ORIGEM_INVALIDA", "message": "Origem não autorizada."},
                )
            else:
                response = await call_next(request)
            response.headers["X-Request-ID"] = request_id
            if request.url.path != "/health":
                logger.info(
                    "request",
                    extra={
                        "method": request.method,
                        "path": request.url.path,
                        "status": response.status_code,
                        "duration_ms": round((time.perf_counter() - inicio) * 1000),
                    },
                )
            return response
        finally:
            request_id_var.reset(token)
