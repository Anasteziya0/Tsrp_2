"""
Задание 5.4: Работа с заголовками
"""
from fastapi import APIRouter, Depends
from datetime import datetime
from app.task_5_4.headers import CommonHeaders

router = APIRouter(prefix="/5.4", tags=["Задание 5.4"])


@router.get("/headers")
async def get_headers(headers: CommonHeaders = Depends()):
    """Возвращает заголовки User-Agent и Accept-Language"""
    return {
        "User-Agent": headers.user_agent,
        "Accept-Language": headers.accept_language
    }


@router.get("/info")
async def get_info(headers: CommonHeaders = Depends()):
    """Возвращает заголовки с дополнительной информацией"""
    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": {
            "User-Agent": headers.user_agent,
            "Accept-Language": headers.accept_language
        },
        "X-Server-Time": datetime.utcnow().isoformat()
    }