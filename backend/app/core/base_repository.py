from sqlalchemy import CursorResult, text

from core.db import db


class BaseRepository:
    @classmethod
    async def execute(
        cls, stmt: str, *, commit=False, params: dict = None
    ) -> CursorResult:
        stmt = text(stmt)
        async with db.engine.connect() as conn:
            try:
                if params:
                    res = await conn.execute(stmt, params)
                else:
                    res = await conn.execute(stmt)
            except:
                await conn.rollback()
                raise
            if commit:
                await conn.commit()
            return res
