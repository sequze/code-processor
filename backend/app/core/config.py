from functools import cached_property

from pydantic import BaseModel
from pydantic_settings import BaseSettings
import pika
import logging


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


RMQ_HOST = "broker"
RMQ_PORT = 5672

RMQ_USER = "guest"
RMQ_PASSWORD = "guest"

MQ_EXCHANGE = ""
MQ_ROUTING_KEY = "compiler"


class Settings(BaseSettings):
    api_prefix: APIPrefix = APIPrefix()
    broker: RabbitConfig


rabbit_settings = RabbitConfig(
    host=RMQ_HOST,
    port=RMQ_PORT,
    username=RMQ_USER,
    password=RMQ_PASSWORD,
    exchange=MQ_EXCHANGE,
    routing_key=MQ_ROUTING_KEY,
)

settings = Settings(broker=rabbit_settings)


def get_connection() -> pika.BlockingConnection:
    return pika.BlockingConnection(
        parameters=settings.broker.connection_params,
    )
