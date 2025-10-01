from .schemas import SAuthRequest
from core.models import User, Session
from uuid import uuid4, UUID


class LoginExistsError(Exception):
    pass

class UserNotFoundError(Exception):
    pass

class UserAuthService:
    users = []
    sessions = []
    @classmethod
    def register(cls, data: SAuthRequest) -> User:
        for u in cls.users:
            if u.login == data.login:
                raise LoginExistsError
        u = User(**data.model_dump(), id=uuid4())
        cls.users.append(u)
        return u

    @classmethod
    def _find_user_by_id(cls, id: UUID) -> User:
        for u in cls.users:
            if u.id == id:
                return u
        raise UserNotFoundError

    @classmethod
    def login(cls, data: SAuthRequest) -> UUID:
        for u in cls.users:
            if u.login == data.login and u.password == data.password:
                session = Session(session_id=uuid4(), user_id=u.id)
                cls.sessions.append(session)
                return session.session_id
        raise UserNotFoundError

    @classmethod
    def authenticate(cls, token: str) -> User:
        for s in cls.sessions:
            if str(s.session_id) == token:
                return cls._find_user_by_id(s.user_id)
        return None
