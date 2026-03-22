"""
Задание 3.1: Создание пользователя
"""
from fastapi import APIRouter, status
from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional

router = APIRouter(prefix="/3.1", tags=["Задание 3.1"])


class UserCreate(BaseModel):
    """Модель для создания пользователя"""
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    age: Optional[int] = Field(None, ge=1, le=150)
    is_subscribed: Optional[bool] = Field(False)

    @field_validator('name')
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError('Имя не может быть пустым')
        return v.strip()


@router.post("/create_user", response_model=UserCreate, status_code=status.HTTP_201_CREATED)
async def create_user(user_data: UserCreate):
    """
    Создание пользователя
    
    Принимает данные пользователя и возвращает их после валидации
    """
    return user_data