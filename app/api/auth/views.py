from fastapi import APIRouter, Form, HTTPException, status
from uuid import uuid4
router = APIRouter()

users = {}


@router.post("/register", status_code=201)
async def register(
    username: str = Form(...),
    password: str = Form(...),
):
    users[username] = {
        "password": password,
    }

@router.post("/login")
async def login(
    username: str = Form(...),
    password: str = Form(...),
):
    if not(username in users and password == users[username].get("password")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect login or password"
        )
    token = uuid4()
    users[username]["token"] = token
    return {
        "token": token,
    }

