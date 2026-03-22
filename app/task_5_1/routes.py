"""
Задание 5.1: Базовая cookie-аутентификация
"""
import uuid
from fastapi import APIRouter, HTTPException, status, Request, Response, Form
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/5.1", tags=["Задание 5.1"])

# Хранилища
users_db = {
    "user123": {"password": "password123", "profile": {
        "user_id": "user123", "username": "user123", 
        "email": "user@example.com", "name": "Test User"
    }}
}
sessions_db = {}


def verify_credentials(username: str, password: str) -> bool:
    user = users_db.get(username)
    return user and user["password"] == password


@router.post("/login")
async def login(username: str = Form(...), password: str = Form(...)):
    if not verify_credentials(username, password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"message": "Invalid credentials"}
        )
    
    session_token = str(uuid.uuid4())
    sessions_db[session_token] = username
    
    response = JSONResponse(content={"message": "Login successful"})
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        max_age=300
    )
    return response


@router.get("/user")
async def get_user(request: Request):
    session_token = request.cookies.get("session_token")
    
    if not session_token or session_token not in sessions_db:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"message": "Unauthorized"}
        )
    
    username = sessions_db[session_token]
    return users_db[username]["profile"]