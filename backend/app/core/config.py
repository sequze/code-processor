from functools import cached_property

from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict
import pika
import logging
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent.parent.resolve()

ENV_PATH = BASE_DIR / ".env"

if not ENV_PATH.exists():
    ENV_PATH = BASE_DIR / ".env.example"


def configure_logging(level: int = logging.INFO):
    logging.basicConfig(
        level=level,
        datefmt="%Y-%m-%d %H:%M:%S",
        format="[%(asctime)s.%(msecs)03d] %(funcName)20s %(module)s:%(lineno)d %(levelname)-8s - %(message)s",
    )


class APIPrefix(BaseModel):
    prefix: str = "/api"
    tasks: str = ""


class RabbitConfig(BaseModel):
    host: str
    port: int
    username: str
    password: str
    exchange: str
    routing_key: str

    @cached_property
    def connection_params(self) -> pika.ConnectionParameters:
        return pika.ConnectionParameters(
            host=self.host,
            port=self.port,
            credentials=pika.PlainCredentials(self.username, self.password),
        )


class RedisConfig(BaseModel):
    host: str
    port: int


class DbConfig(BaseModel):
    name: str
    port: int
    host: str
    user: str
    password: str

    @property
    def url(self):
        return f"postgresql+asyncpg://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"


class Settings(BaseSettings):
    api_prefix: APIPrefix = APIPrefix()
    broker: RabbitConfig
    db: DbConfig
    model_config = SettingsConfigDict(
        env_file=ENV_PATH,
        case_sensitive=False,
        env_nested_delimiter="__",
        env_prefix="APP__",
    )
    redis: RedisConfig


settings = Settings()


def get_connection() -> pika.BlockingConnection:
    return pika.BlockingConnection(
        parameters=settings.broker.connection_params,
    )
