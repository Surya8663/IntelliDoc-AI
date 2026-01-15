from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

router = APIRouter()

class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str

@router.post("/signup")
def signup(user: UserCreate):
    return {"message": "User created", "user_id": 1}

@router.post("/login")
def login(email: str, password: str):
    return {"token": "abc123", "user_id": 1}

@router.get("/me")
def me():
    return {"id": 1, "email": "test@test.com"}

@router.get("/users")
def users():
    return {"users": [{"id": 1, "email": "test@test.com"}]}
