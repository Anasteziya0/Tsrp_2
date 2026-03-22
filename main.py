"""
Главное приложение FastAPI
Объединяет все задания контрольной работы
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Импорт всех роутеров (исправлено - обычные имена)
from app.task_3_1 import routes as routes_3_1
from app.task_3_2 import routes as routes_3_2
from app.task_5_1 import routes as routes_5_1
from app.task_5_2 import routes as routes_5_2
from app.task_5_3 import routes as routes_5_3
from app.task_5_4 import routes as routes_5_4
from app.task_5_5 import routes as routes_5_5

app = FastAPI(
    title="Контрольная работа №2",
    description="Технологии разработки серверных приложений",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение всех роутеров
app.include_router(routes_3_1.router)
app.include_router(routes_3_2.router)
app.include_router(routes_5_1.router)
app.include_router(routes_5_2.router)
app.include_router(routes_5_3.router)
app.include_router(routes_5_4.router)
app.include_router(routes_5_5.router)


@app.get("/")
async def root():
    """Корневой маршрут со списком всех заданий"""
    return {
        "message": "Контрольная работа №2",
        "assignments": {
            "3.1": {
                "prefix": "/3.1",
                "endpoints": ["POST /create_user"],
                "description": "Создание пользователя с валидацией"
            },
            "3.2": {
                "prefix": "/3.2",
                "endpoints": [
                    "GET /product/{product_id}",
                    "GET /products/search"
                ],
                "description": "Работа с продуктами"
            },
            "5.1": {
                "prefix": "/5.1",
                "endpoints": [
                    "POST /login",
                    "GET /user"
                ],
                "description": "Базовая cookie-аутентификация"
            },
            "5.2": {
                "prefix": "/5.2",
                "endpoints": [
                    "POST /login",
                    "GET /profile"
                ],
                "description": "Подписанные cookies (itsdangerous)"
            },
            "5.3": {
                "prefix": "/5.3",
                "endpoints": [
                    "POST /login",
                    "GET /profile"
                ],
                "description": "Динамическое продление сессии"
            },
            "5.4": {
                "prefix": "/5.4",
                "endpoints": [
                    "GET /headers",
                    "GET /info"
                ],
                "description": "Работа с заголовками запросов"
            },
            "5.5": {
                "prefix": "/5.5",
                "endpoints": [
                    "POST /login",
                    "POST /refresh",
                    "GET /profile",
                    "GET /protected",
                    "GET /admin-only",
                    "POST /logout",
                    "POST /register"
                ],
                "description": "JWT аутентификация"
            }
        },
        "docs": "/docs",
        "total_endpoints": 15
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)