import json
from fastapi import APIRouter, Query, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import redis.asyncio as redis

from app import models, schemas
from app.database import get_db
from app.security import get_current_user
from app.redis_client import get_redis, invalidate_user_tasks_cache
router = APIRouter(prefix="/tasks", tags=["Tasks"])

# Имитация тяжелой фоновой задачи (например, отправка письма или пуша)
def send_task_notification(email: str, task_title: str):
    print(f"---[BACKGROUND] Sending notification to {email}: created task '{task_title}' ---")

# 1. Создание задачи + фоновое уведомление + сброс кэша
@router.post("/", response_model=schemas.TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    task: schemas.TaskCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
    cache: redis.Redis = Depends(get_redis)
):
    new_task = models.Task(**task.model_dump(), owner_id=current_user.id)
    db.add(new_task) # add() не делает запрос в сеть, поэтому тут await НЕ нужен
    await db.commit() # Сохраняем в PostgreSQL (аналог COMMIT в SQL)
    await db.refresh(new_task) # Обновляем объект, чтобы получить сгенерированный базой id

    # Инвалидация (удаление) устаревшего кэша списка задач этого пользователя
    await invalidate_user_tasks_cache(cache, current_user.id)

    # Ставим фоновую задачу: она выполнится ПОСЛЕ того, как сервер отдаст ответ клиенту
    background_tasks.add_task(
        send_task_notification,
        current_user.email,
        new_task.title
    )

    return new_task

# 2. Получение всех задач с кэшированием на 60 секунд
@router.get("/", response_model=list[schemas.TaskResponse])
async def get_all_tasks(
    is_done: bool | None = Query(default=None, description="Filter on done state"),
    priority: int | None = Query(default=None, ge=1, le=5, description="Filter on priority (1-5)"),
    limit: int = Query(default=10, ge=1, le=100, description="Number of tasks per page"),
    offset: int = Query(default=0, ge=0, description="Number of tasks to skip"),
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
    cache: redis.Redis = Depends(get_redis),
):
    cache_key = f"tasks_user_{current_user.id}:done={is_done}:prio={priority}:lim={limit}:off={offset}"

    # 1. Сначала ищем данные в Redis (Cache Hit)
    cached_tasks = await cache.get(cache_key)
    if cached_tasks:
        return json.loads(cached_tasks)

    # 2. Если в кэше пусто — идем в PostgreSQL (Cache Miss). Строим динамический SQL-запрос
    query = select(models.Task).filter(models.Task.owner_id == current_user.id)

    if is_done is not None:
        query = query.filter(models.Task.is_done == is_done)
    if priority is not None:
        query = query.filter(models.Task.priority == priority)

    # Сортируем по id (чтобы порядок при пагинации не прыгал) и режем страницу
    query = query.order_by(models.Task.id).limit(limit).offset(offset)

    result = await db.execute(query)
    tasks = result.scalars().all() # scalars().all() достает чистый список объектов Task

    # 3. Сохраняем результат в Redis на 60 секунд (ex=60)
    tasks_data = [schemas.TaskResponse.model_validate(t).model_dump() for t in tasks]
    await cache.set(cache_key, json.dumps(tasks_data), ex=60)
    return tasks

@router.get("/{task_id}", response_model=schemas.TaskResponse)
async def get_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    query = select(models.Task).filter(
        models.Task.id == task_id,
        models.Task.owner_id == current_user.id
    )
    result = await db.execute(query)
    task = result.scalar_one_or_none()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task

@router.put("/{task_id}", response_model=schemas.TaskResponse)
async def update_task(task_id: int,
    task_data: schemas.TaskCreate,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
    cache: redis.Redis = Depends(get_redis),
):
    query = select(models.Task).filter(
        models.Task.id == task_id,
        models.Task.owner_id == current_user.id
    )
    result = await db.execute(query)
    task = result.scalar_one_or_none()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    for key, value in task_data.model_dump().items():
        setattr(task, key, value)

    await db.commit()
    await db.refresh(task)

    # Инвалидация (удаление) устаревшего кэша списка задач этого пользователя
    await invalidate_user_tasks_cache(cache, current_user.id)

    return task

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
    cache: redis.Redis = Depends(get_redis),
):
    query = select(models.Task).filter(
        models.Task.id == task_id,
        models.Task.owner_id == current_user.id
    )
    result = await db.execute(query)
    task = result.scalar_one_or_none()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    await db.delete(task)
    await db.commit()

    # Инвалидация (удаление) устаревшего кэша списка задач этого пользователя
    await invalidate_user_tasks_cache(cache, current_user.id)

    return