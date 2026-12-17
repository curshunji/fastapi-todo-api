# --- Pydantic-схемы ---
from pydantic import BaseModel, ConfigDict, Field, EmailStr, field_validator


class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=100, description="Title of the task")
    description: str | None = Field(default=None, max_length=500, description="Description of the task")
    is_done : bool = False
    priority : int = Field(default=1, ge=1, le=5, description="Priority from 1 to 5")

    # Автоматически обрезаем пробелы в начале и конце названия задачи
    @field_validator("title")
    @classmethod
    def strip_title(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Title cannot be of only spaces")
        return cleaned

class TaskCreate(TaskBase):
    pass

class TaskResponse(TaskBase):
    id: int
    # Позволяет Pydantic читать данные напрямую из объектов SQLAlchemy (а не только из dict)
    model_config = ConfigDict(from_attributes=True)

class UserCreate(BaseModel):
    email: str = Field(..., min_length=1, max_length=100, description="Email of the user")
    password: str = Field(..., min_length=8, max_length=100, description="Password, min 8 characters")

class UserResponse(BaseModel):
    id: int
    email: str
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str