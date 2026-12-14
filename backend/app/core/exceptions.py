"""Erros de domínio compartilhados pelos módulos.

Services e policies levantam estes erros; o handler registrado no main.py
converte cada um na resposta HTTP correspondente. Assim o service não
depende do FastAPI.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class AppError(Exception):
    status_code = 400
    code = "BAD_REQUEST"

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        extra: dict | None = None,
        dados: dict | None = None,
    ):
        super().__init__(message)
        self.message = message
        # Campos a mais no topo da resposta (ex.: `volta_em` do limite diário); nunca sobrescrevem code/message
        self.extra = extra or {}
        # Informação extra para a tela (ex.: o material repetido); vai em "dados" na resposta
        self.dados = dados
        if code:
            self.code = code


class NotFoundError(AppError):
    status_code = 404
    code = "NOT_FOUND"


class ConflictError(AppError):
    status_code = 409
    code = "CONFLICT"


class UnauthorizedError(AppError):
    status_code = 401
    code = "UNAUTHORIZED"


class ForbiddenError(AppError):
    status_code = 403
    code = "FORBIDDEN"


class GoneError(AppError):
    status_code = 410
    code = "GONE"


class TooManyRequestsError(AppError):
    status_code = 429
    code = "MUITAS_TENTATIVAS"


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def _handle_app_error(_: Request, exc: AppError) -> JSONResponse:
        conteudo = {**exc.extra, "code": exc.code, "message": exc.message}
        if exc.dados is not None:
            conteudo["dados"] = exc.dados
        return JSONResponse(status_code=exc.status_code, content=conteudo)
