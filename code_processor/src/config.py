import logging
import pika
from pathlib import Path
from dataclasses import dataclass
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).parent.parent.resolve()
ENV_PATH = BASE_DIR / ".env"

if not ENV_PATH.exists():
    ENV_PATH = BASE_DIR / ".env.example"


def configure_logging(level: int = logging.INFO):
    logging.basicConfig(
        level=level,
        datefmt="%Y-%m-%d %H:%M:%S",
        format="[%(asctime)s.%(msecs)03d] %(funcName)20s %(module)s:%(lineno)d %(levelname)-8s - %(message)s",
    )


class RabbitConfig(BaseModel):
    host: str
    port: int
    username: str
    password: str
    exchange: str
    routing_key: str

    @property
    def connection_params(self) -> pika.ConnectionParameters:
        return pika.ConnectionParameters(
            host=self.host,
            port=self.port,
            credentials=pika.PlainCredentials(self.username, self.password),
        )


# rabbit_settings = RabbitConfig(
#     host=RMQ_HOST,
#     port=RMQ_PORT,
#     username=RMQ_USER,
#     password=RMQ_PASSWORD,
#     exchange=MQ_EXCHANGE,
#     routing_key=MQ_ROUTING_KEY,
#     connection_params=connection_params,
# )


@dataclass
class RunConfig:
    filename: str
    compile_cmd: list[str] | None
    run_cmd: list[str]


LANG_CONFIGS: dict[str, RunConfig] = {
    "gcc": RunConfig(
        filename="main.c",
        compile_cmd=["gcc", "main.c", "-o", "main"],
        run_cmd=["./main"],
    ),
    "clang": RunConfig(
        filename="main.c",
        compile_cmd=["clang", "main.c", "-o", "main"],
        run_cmd=["./main"],
    ),
    "python": RunConfig(
        filename="main.py",
        compile_cmd=None,
        run_cmd=["python3", "main.py"],
    ),
}


class DbConfig(BaseModel):
    name: str
    port: int
    host: str
    user: str
    password: str

    @property
    def url(self):
        return f"postgresql+psycopg://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"


class Settings(BaseSettings):
    lang_configs: dict[str, RunConfig] = LANG_CONFIGS
    broker: RabbitConfig
    model_config = SettingsConfigDict(
        env_file=ENV_PATH,
        case_sensitive=False,
        env_nested_delimiter="__",
        env_prefix="APP__",
    )
    db: DbConfig


settings = Settings()
