import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool

import fakeredis.aioredis
from app.redis_client import get_redis

from app.database import Base, get_db
from app.main import app

SQLALCHEMY_TEST_DATABASE_URL = "sqlite+aiosqlite://"

engine = create_async_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal =async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,)

@pytest.fixture(name="db")
async def session_fixture():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with TestingSessionLocal() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.fixture(name="client")
async def client_fixture(db):
    async def override_get_db():
        yield db

    # Создаем изолированный фейковый Redis в памяти на время теста
    fake_redis = fakeredis.aioredis.FakeRedis(decode_responses=True)
    async def override_get_redis():
        return fake_redis

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_redis] = override_get_redis

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac

    await fake_redis.aclose()
    app.dependency_overrides.clear()

@pytest.fixture(name="auth_headers")
async def auth_headers_fixture(client):
    await client.post("/auth/register", json={"email": "user@example.com", "password": "password123"})
    response = await client.post("/auth/login", data={"username": "user@example.com", "password": "password123"})
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
