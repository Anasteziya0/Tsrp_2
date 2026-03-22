"""
Задание 5.5: JWT аутентификация
"""
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import HTTPAuthorizationCredentials
import jwt

from app.task_5_5.models import LoginRequest, TokenResponse, UserCreate, UserProfile
from app.task_5_5.dependencies import (
    SECRET_KEY, ALGORITHM, security,
    verify_token, get_current_user, require_admin
)

router = APIRouter(prefix="/5.5", tags=["Задание 5.5"])

ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

users_db = {
    "user123": {
        "password": "password123",
        "email": "user@example.com",
        "name": "Test User",
        "role": "user"
    },
    "admin": {
        "password": "admin123",
        "email": "admin@example.com",
        "name": "Admin User",
        "role": "admin"
    }
}

refresh_tokens_db = set()

def verify_credentials(username: str, password: str) -> Optional[dict]:
    user = users_db.get(username)
    if user and user["password"] == password:
        return {
            "username": username,
            "email": user["email"],
            "name": user["name"],
            "role": user["role"]
        }
    return None

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

@router.post("/login", response_model=TokenResponse)
async def login(login_data: LoginRequest):
    user = verify_credentials(login_data.username, login_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access = create_access_token({"sub": user["username"], "role": user["role"]})
    refresh = create_refresh_token({"sub": user["username"], "role": user["role"]})
    refresh_tokens_db.add(refresh)

    return TokenResponse(access_token=access, refresh_token=refresh, expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60)

@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(refresh_token: str):
    if refresh_token not in refresh_tokens_db:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    payload = verify_token(refresh_token, "refresh")
    username = payload.get("sub")
    if not username or username not in users_db:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    user = users_db[username]
    new_access = create_access_token({"sub": username, "role": user["role"]})
    new_refresh = create_refresh_token({"sub": username, "role": user["role"]})

    refresh_tokens_db.remove(refresh_token)
    refresh_tokens_db.add(new_refresh)

    return TokenResponse(access_token=new_access, refresh_token=new_refresh, expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60)

@router.get("/profile", response_model=UserProfile)
async def get_profile(current_user: dict = Depends(get_current_user)):
    user = users_db.get(current_user["username"])
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserProfile(username=current_user["username"], email=user["email"], name=user["name"], role=user["role"])

@router.get("/protected")
async def protected_route(current_user: dict = Depends(get_current_user)):
    return {"message": "Access granted", "user": current_user["username"]}

@router.get("/admin-only")
async def admin_only(admin_user: dict = Depends(require_admin)):
    return {"message": "Welcome admin", "admin": admin_user["username"]}

@router.post("/logout")
async def logout(refresh_token: str):
    if refresh_token in refresh_tokens_db:
        refresh_tokens_db.remove(refresh_token)
        return {"message": "Logged out"}
    raise HTTPException(status_code=400, detail="Invalid refresh token")

@router.post("/register", status_code=201)
async def register(user_data: UserCreate):
    if user_data.username in users_db:
        raise HTTPException(status_code=400, detail="Username already exists")
    users_db[user_data.username] = {
        "password": user_data.password,
        "email": user_data.email,
        "name": user_data.name,
        "role": "user"
    }
    return {"message": "User created", "username": user_data.username}

@router.get("/token-info")
async def get_token_info(credentials: HTTPAuthorizationCredentials = Depends(security)):
    payload = verify_token(credentials.credentials, "access")
    return {
        "username": payload.get("sub"),
        "role": payload.get("role"),
        "expires_at": datetime.fromtimestamp(payload.get("exp")).isoformat()
    }