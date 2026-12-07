"""Rate limit (slowapi) com storage no Redis, compartilhado entre as instâncias da API.

Uso numa rota (o parâmetro `request: Request` é obrigatório para o slowapi):

    @router.post("/login")
    @limiter.limit("5/minute")
    async def login(request: Request, ...): ...

O IP do aluno chega pelo `X-Forwarded-For` que o SvelteKit repassa; o
uvicorn roda com `--proxy-headers` para usá-lo como `request.client.host`.
"""

from fastapi import FastAPI
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.config import get_settings

limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=get_settings().redis_url,
    # Sem Redis (ex.: rodando só o uvicorn local), cai para memória em vez de derrubar a rota
    in_memory_fallback_enabled=True,
)


def configurar_rate_limit(app: FastAPI) -> None:
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
