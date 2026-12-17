from fastapi import Depends, HTTPException, status, APIRouter
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import query

from app import models, schemas
from app.database import get_db
from app.security import get_current_user

router = APIRouter(prefix="/tasks", tags=["Tasks"])

@router.post("/", response_model=schemas.TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    task: schemas.TaskCreate,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    new_task = models.Task(**task.model_dump(), owner_id=current_user.id)
    db.add(new_task) # add() не делает запрос в сеть, поэтому тут await НЕ нужен
    await db.commit() # Сохраняем в PostgreSQL (аналог COMMIT в SQL)
    await db.refresh(new_task) # Обновляем объект, чтобы получить сгенерированный базой id
    return new_task

@router.get("/", response_model=list[schemas.TaskResponse])
async def get_all_tasks(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    query = select(models.Task).filter(models.Task.owner_id == current_user.id)
    result = await db.execute(query)
    return result.scalars().all() # scalars().all() достает чистый список объектов Task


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
    for key, value in task_data.model_dump().items():
        setattr(task, key, value)

    await db.commit()
    await db.refresh(task)
    return task

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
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

    await db.delete(task)
    await db.commit()
    return