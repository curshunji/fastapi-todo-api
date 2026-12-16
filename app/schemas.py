# --- Pydantic-схемы ---
from pydantic import BaseModel, ConfigDict


class TaskBase(BaseModel):
    title: str
    description: str | None = None
    is_done : bool = False
    priority : int = 1

class TaskCreate(TaskBase):
    pass

class TaskResponse(TaskBase):
    id: int
    # Позволяет Pydantic читать данные напрямую из объектов SQLAlchemy (а не только из dict)
    model_config = ConfigDict(from_attributes=True)

class UserCreate(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str