from config import settings
from sqlalchemy import text, CursorResult, create_engine


class DbHelper:
    def __init__(self, dsn: str):
        self.engine = create_engine(
            dsn,
            echo=False,
            pool_size=50,
            max_overflow=10,
        )


db = DbHelper(settings.db.url)


class Repository:
    @classmethod
    def execute(cls, stmt: str, *, commit=False, params: dict = None) -> CursorResult:
        stmt = text(stmt)
        with db.engine.connect() as conn:
            try:
                if params:
                    res = conn.execute(stmt, params)
                else:
                    res = conn.execute(stmt)
            except:
                conn.rollback()
                raise
            if commit:
                conn.commit()
            return res

    @classmethod
    def create_result(
        cls,
        status: str,
        error_message: str,
        output: str,
    ) -> int:
        stmt = "insert into results (status, error_message, output) values (:status, :error_message, :output) returning id"
        params = {
            "status": status,
            "error_message": error_message,
            "output": output,
        }
        id = cls.execute(stmt, params=params, commit=True)
        return id.one()[0]

    @classmethod
    def complete_task(cls, id: int, result_id: int):
        """Update task result_id and status"""
        stmt = "update tasks set result_id=:result_id, status='ready' where id=:id"
        cls.execute(stmt, params={"id": id, "result_id": result_id}, commit=True)
