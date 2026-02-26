import logging

import redis.asyncio as aioredis
from core.config import settings

log = logging.getLogger(__name__)


class RedisHelper:
    def __init__(self, host: str, port: int):
        self.redis_obj = aioredis.Redis(
            host=host,
            port=port,
            decode_responses=True,
        )

    async def set(self, key: str, value: dict) -> None:
        log.debug(f"Setting key {key} value {value}")
        await self.redis_obj.hset(key, mapping=value)

    async def get(self, key: str) -> dict | None:
        res = await self.redis_obj.hgetall(key)
        log.debug(f"Result of getting key: {res}")
        return res


redis_helper = RedisHelper(settings.redis.host, settings.redis.port)
