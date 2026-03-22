"""
Задание 5.3: Динамическое продление сессии
"""
import time
from datetime import datetime
from typing import Optional, Tuple
from fastapi import APIRouter, HTTPException, status, Request, Response, Form
from fastapi.responses import JSONResponse
from itsdangerous import URLSafeTimedSerializer, BadSignature

router = APIRouter(prefix="/5.3", tags=["Задание 5.3"])

SECRET_KEY = "dynamic-session-secret-key-2024"
serializer = URLSafeTimedSerializer(SECRET_KEY)

users_db = {
    "user123": {"password": "password123", "profile": {
        "user_id": "user123", "username": "user123",
        "email": "user@example.com", "name": "Test User"
    }}
}
sessions_db = {}

SESSION_MAX_AGE = 300  # 5 минут
RENEW_THRESHOLD = 180   # 3 минуты


def verify_credentials(username: str, password: str) -> bool:
    user = users_db.get(username)
    return user and user["password"] == password


def create_session_token(user_id: str, timestamp: Optional[int] = None) -> str:
    if timestamp is None:
        timestamp = int(time.time())
    data = f"{user_id}.{timestamp}"
    signature = serializer.dumps(data)
    return f"{user_id}.{timestamp}.{signature}"


def verify_session_token(token: str) -> Tuple[Optional[str], Optional[int]]:
    try:
        parts = token.split('.')
        if len(parts) != 3:
            return None, None
        
        user_id, timestamp_str, signature = parts
        timestamp = int(timestamp_str)
        
        data = f"{user_id}.{timestamp}"
        expected = serializer.dumps(data)
        
        if signature != expected.split('.')[-1]:
            return None, None
        
        return user_id, timestamp
    except (ValueError, IndexError):
        return None, None


@router.post("/login")
async def login(username: str = Form(...), password: str = Form(...)):
    if not verify_credentials(username, password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"message": "Invalid credentials"}
        )
    
    current_time = int(time.time())
    token = create_session_token(username, current_time)
    
    sessions_db[username] = {"last_activity": current_time}
    
    response = JSONResponse(content={"message": "Login successful"})
    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        max_age=SESSION_MAX_AGE
    )
    return response


@router.get("/profile")
async def get_profile(request: Request, response: Response):
    token = request.cookies.get("session_token")
    
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"message": "Session expired"}
        )
    
    user_id, token_time = verify_session_token(token)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"message": "Invalid session"}
        )
    
    current_time = int(time.time())
    session_data = sessions_db.get(user_id, {})
    last_activity = session_data.get("last_activity", token_time)
    elapsed = current_time - last_activity
    
    if elapsed >= SESSION_MAX_AGE:
        if user_id in sessions_db:
            del sessions_db[user_id]
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"message": "Session expired"}
        )
    
    if elapsed >= RENEW_THRESHOLD:
        new_token = create_session_token(user_id, current_time)
        response.set_cookie(
            key="session_token",
            value=new_token,
            httponly=True,
            max_age=SESSION_MAX_AGE
        )
        sessions_db[user_id]["last_activity"] = current_time
    
    return users_db[user_id]["profile"]