"""
Задание 5.2: Подписанные cookies (itsdangerous)
"""
from fastapi import APIRouter, HTTPException, status, Request, Response, Form
from fastapi.responses import JSONResponse
from itsdangerous import URLSafeTimedSerializer, BadSignature

router = APIRouter(prefix="/5.2", tags=["Задание 5.2"])

SECRET_KEY = "signed-cookie-secret-key-2024"
serializer = URLSafeTimedSerializer(SECRET_KEY)

users_db = {
    "user123": {"password": "password123", "profile": {
        "user_id": "user123", "username": "user123",
        "email": "user@example.com", "name": "Test User"
    }}
}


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
    
    signed_token = serializer.dumps(username)
    
    response = JSONResponse(content={"message": "Login successful"})
    response.set_cookie(
        key="session_token",
        value=signed_token,
        httponly=True,
        max_age=300
    )
    return response


@router.get("/profile")
async def get_profile(request: Request):
    session_token = request.cookies.get("session_token")
    
    if not session_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"message": "Unauthorized"}
        )
    
    try:
        username = serializer.loads(session_token)
        return users_db[username]["profile"]
    except BadSignature:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"message": "Invalid session"}
        )