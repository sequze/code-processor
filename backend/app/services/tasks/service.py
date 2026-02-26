import json
import logging
from core.models import Task, TaskStatus, Result
from services.tasks.repository import TasksRepository
from services.tasks.schemas import SCreateTask
from producer import send_message

log = logging.getLogger(__name__)


def escape_code_for_json(code):
    """
    Экранирует код C для безопасной передачи в JSON
    """
    if code is None:
        return ""
    escaped = json.dumps(code)[1:-1]
    return escaped


tasks = []


class TaskNotFoundError(Exception):
    pass


class TasksService:
    repository = TasksRepository

    @classmethod
    async def get_task_by_id(cls, id: int) -> Task | None:
        task_rows = await cls.repository.get_by_id(id)
        if task_rows:
            return Task(
                id=task_rows[0],
                status=task_rows[1],
                compiler_name=task_rows[2],
                program=task_rows[3],
            )
        return None

    @classmethod
    async def create(cls, data: SCreateTask):
        # program = escape_code_for_json(data.program)
        res = await cls.repository.insert(
            status=TaskStatus.in_progress,
            compiler_name=data.compiler_name,
            program=data.program,
        )
        task_id = res[0]
        # task = Task(
        #     status=TaskStatus.in_progress,
        #     compiler_name=data.compiler_name,
        #     program=escape_code_for_json(data.program),
        #     result=None,
        # )
        send_message(
            {
                "id": str(task_id),
                "code": data.program,
                "compiler": data.compiler_name,
            }
        )
        return task_id

    # @classmethod
    # def commit(cls, id: UUID, result: Result):
    #     task = cls.get_task(id)
    #     if task is None:
    #         raise TaskNotFoundError()
    #     task.result = result
    #     task.status = TaskStatus.ready

    @classmethod
    async def get_status(cls, id: int):
        task = await cls.get_task_by_id(id)
        if not task:
            raise TaskNotFoundError
        return task.status

    @classmethod
    async def get_result(cls, id: int):
        result_rows = await cls.repository.get_result_by_task_id(id)
        if result_rows[0] == None:
            raise TaskNotFoundError
        return Result(
            status=result_rows[0],
            error_message=result_rows[1],
            output=result_rows[2],
        )
