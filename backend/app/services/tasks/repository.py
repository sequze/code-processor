from core.base_repository import BaseRepository

"""execute(cls, stmt, *, commit=False, params: dict = None)"""


class TasksRepository(BaseRepository):
    @classmethod
    async def get_by_id(cls, id: int):
        stmt = "select * from tasks where tasks.id = :id"
        res = await cls.execute(stmt, params={"id": id})
        return res.one_or_none()

    @classmethod
    async def get_result_by_task_id(cls, id: int):
        stmt = "select r.status, error_message, output from tasks t left join results r on t.result_id = r.id where t.id = :id"
        res = await cls.execute(stmt, params={"id": id})
        return res.one_or_none()

    @classmethod
    async def insert(
        cls,
        status: str,
        compiler_name: str,
        program: str,
        result_id: int | None = None,
    ):
        stmt = (
            "insert into tasks (status, compiler_name, program, result_id)"
            " values (:status, :compiler_name, :program, :result_id) returning id"
        )
        params = {
            "status": status,
            "compiler_name": compiler_name,
            "program": program,
            "result_id": result_id,
        }
        res = await cls.execute(stmt, params=params, commit=True)
        return res.one()

    # @classmethod
    # async def update_result_id(cls, id: int, result_id: int):
    #     stmt = "update tasks set result_id=:result_id where id=:id"
    #     await cls.execute(stmt, params={"id": id, "result_id": result_id}, commit=True)
