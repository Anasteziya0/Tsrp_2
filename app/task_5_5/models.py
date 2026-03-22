from pydantic import BaseModel, EmailStr

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int

class UserCreate(BaseModel):
    username: str
    password: str
    email: EmailStr
    name: str

class UserProfile(BaseModel):
    username: str
    email: str
    name: str
    role: str