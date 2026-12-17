from sqlalchemy.ext.asyncio import create_async_engine,async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base
from app.config import settings

engine = create_async_engine(settings.database_url)
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False, # Обязательно False в асинхронном режиме, чтобы атрибуты не протухали после commit()
)

Base = declarative_base()

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session