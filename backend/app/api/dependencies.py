from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

from core.models import User
from services.auth import UserAuthService

service = UserAuthService

http_bearer = HTTPBearer(auto_error=False)


async def get_current_user(token: Annotated[str, Depends(http_bearer)]) -> User:
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user = await service.authenticate(token.credentials)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user


CurrentUserDep = Annotated[User, Depends(get_current_user)]
