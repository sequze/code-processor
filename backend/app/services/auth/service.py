import logging

from sqlalchemy.exc import SQLAlchemyError

from core.redis_helper import RedisHelper, redis_helper
from .schemas import SAuthRequest
from core.models import User, Session
from uuid import uuid4, UUID
import bcrypt
from .repository import UserRepository

log = logging.getLogger(__name__)


class LoginExistsError(Exception):
    pass


class UserNotFoundError(Exception):
    pass


class AuthError(Exception):
    pass


def hash_pwd(pwd: str) -> str:
    return bcrypt.hashpw(pwd.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def check_pwd(pwd: str, hashed_pwd: str) -> bool:
    return bcrypt.checkpw(pwd.encode("utf-8"), hashed_pwd.encode("utf-8"))


class UserAuthService:
    repository = UserRepository
    sessions = []

    @classmethod
    async def register(cls, data: SAuthRequest) -> User:
        u = await cls._find_user(login=data.login)
        if u:
            raise LoginExistsError
        fields = data.model_dump()
        fields.update(password_hash=hash_pwd(fields.pop("password")))
        await cls.repository.insert(**fields)
        u = await cls._find_user(login=data.login)
        return u

    @classmethod
    async def _find_user(
        cls,
        *,
        id: int | None = None,
        login: str | None = None,
    ) -> User | None:
        if not (login or id) or (login and id):
            return None
        u = None
        if id:
            u = await cls.repository.get_user_by_id(id)
        if login:
            u = await cls.repository.get_user_by_login(login)
        if u:
            return User(id=u[0], login=u[1], password_hash=u[2])
        return None

    @classmethod
    async def login(cls, data: SAuthRequest) -> UUID:
        u = await cls._find_user(login=data.login)
        if u and check_pwd(data.password, u.password_hash):
            token = uuid4()
            await redis_helper.set(str(token), u.model_dump())
            return token
            # session = Session(session_id=uuid4(), user_id=u.id)
            # cls.sessions.append(session)
            # return session.session_id
        raise AuthError

    @classmethod
    async def authenticate(cls, token: str) -> User | None:
        res = await redis_helper.get(token)
        if not res:
            return None
        user = User.model_validate(res)
        return user


print("HELLO WORLD!")