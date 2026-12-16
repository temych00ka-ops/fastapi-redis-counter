import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from redis.asyncio import Redis
from redis.asyncio.retry import Retry
from redis.backoff import NoBackoff
from redis.exceptions import RedisError

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with Redis.from_url(
        os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0"),
        socket_connect_timeout=0.5,
        socket_timeout=1,
        # Повтор INCR после потери ответа может дважды учесть один запрос.
        retry=Retry(NoBackoff(), 0),
    ) as client:
        app.state.redis = client
        yield


app = FastAPI(title="Счётчик запросов", lifespan=lifespan)


@app.exception_handler(RedisError)
async def redis_error(request: Request, exc: RedisError):
    return JSONResponse(status_code=503, content={"status": "error", "redis": "unavailable"})


@app.get("/", summary="Увеличить счётчик и получить его новое значение")
async def index(request: Request) -> dict[str, int]:
    visits = await request.app.state.redis.incr("visits")
    return {"visits": visits}


@app.get("/health", summary="Проверить доступность API и Redis")
async def health(request: Request) -> dict[str, str]:
    await request.app.state.redis.ping()
    return {"status": "ok", "redis": "ok"}
