from pydantic import BaseModel
from pydantic_settings import BaseSettings

class APIPrefix(BaseModel):
    prefix: str = "/api"
    tasks: str = ""

class Settings(BaseSettings):
    api_prefix: APIPrefix = APIPrefix()


settings = Settings()