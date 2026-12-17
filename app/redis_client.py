import redis.asyncio as redis
from sqlalchemy.sql.functions import current_user

from app.config import settings

# Создаем пул подключений к Redis
redis_client = redis.from_url(settings.redis_url, decode_responses=True)

async def get_redis():
    return redis_client

# Удаляет все ключи кэша, относящиеся к конкретному пользователю
async def invalidate_user_tasks_cache(cache: redis.Redis, user_id: int):
    keys = [key async for key in cache.scan_iter(f"tasks_user_{user_id}:*")]
    if keys:
        await cache.delete(*keys)