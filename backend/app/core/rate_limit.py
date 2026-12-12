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
from app.core.redis import get_redis

limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=get_settings().redis_url,
    # Sem Redis (ex.: rodando só o uvicorn local), cai para memória em vez de derrubar a rota
    in_memory_fallback_enabled=True,
)


def configurar_rate_limit(app: FastAPI) -> None:
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


# ---------- Tentativas com bloqueio (login, código de disciplina) ----------
#
# O slowapi limita por IP a partir do request. Para "5 tentativas erradas por
# minuto por e-mail e IP" (RNF-03, RN-16) a chave depende do corpo da
# requisição, então o service usa este contador no Redis: confere antes de
# validar e registra só as falhas. Janela fixa: a primeira falha abre a janela.


def _chave_tentativas(escopo: str, *partes: str) -> str:
    return "tentativas:" + escopo + ":" + ":".join(p.lower() for p in partes)


async def tentativas_esgotadas(escopo: str, partes: tuple[str, ...], limite: int) -> bool:
    valor = await get_redis().get(_chave_tentativas(escopo, *partes))
    return valor is not None and int(valor) >= limite


async def registrar_falha(escopo: str, partes: tuple[str, ...], janela_segundos: int = 60) -> None:
    chave = _chave_tentativas(escopo, *partes)
    async with get_redis().pipeline(transaction=True) as pipe:
        pipe.incr(chave)
        pipe.expire(chave, janela_segundos, nx=True)
        await pipe.execute()


async def limpar_falhas(escopo: str, partes: tuple[str, ...]) -> None:
    await get_redis().delete(_chave_tentativas(escopo, *partes))
