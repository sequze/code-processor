from sqlalchemy.ext.asyncio import create_async_engine
from core.config import settings


class DbHelper:
    def __init__(self, dsn: str):
        self.engine = create_async_engine(
            dsn,
            echo=False,
            pool_size=50,
            max_overflow=10,
        )


db = DbHelper(settings.db.url)
