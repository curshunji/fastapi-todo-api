from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.redis_client import redis_client
from app.database import engine

from app import models
from app.routers import auth, tasks

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Код ДО yield выполняется один раз при старте сервера
    print("🚀 Приложение запускается: проверяем подключения...")
    yield
    # Код ПОСЛЕ yield выполняется при остановке сервера (Ctrl+C / docker compose down)
    print("🛑 Приложение останавливается: закрываем пулы соединений...")
    await redis_client.aclose()
    await engine.dispose()

app = FastAPI(title="To-Do App", lifespan=lifespan)

app.include_router(auth.router)
app.include_router(tasks.router)
