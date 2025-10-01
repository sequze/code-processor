from pydantic import BaseModel


class SAuthRequest(BaseModel):
    login: str
    password: str