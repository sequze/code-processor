from fastapi import APIRouter, HTTPException
from services.auth.schemas import SAuthRequest

from services.auth.service import (
    UserAuthService,
    LoginExistsError,
    UserNotFoundError,
    AuthError,
)

router = APIRouter()

service = UserAuthService


@router.post("/register", status_code=201)
async def register(
    data: SAuthRequest,
):
    try:
        await service.register(data)
        return {"status": "success"}
    except LoginExistsError:
        raise HTTPException(status_code=409, detail="Login already exists")


@router.post("/login")
async def login(
    data: SAuthRequest,
):
    try:
        token = await service.login(data)

        return {
            "token": token,
            "token_type": "bearer",
        }
    except AuthError:
        raise HTTPException(status_code=401, detail="Incorrect username or password")
