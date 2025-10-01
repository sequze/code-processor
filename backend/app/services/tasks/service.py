import json

from core.models import Task, TaskStatus, Result
from services.tasks.schemas import SCreateTask
from uuid import uuid4, UUID

from producer import send_message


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
    @classmethod
    def get_task(cls, uuid: UUID):
        task = None
        for i in tasks:
            if i.uuid == uuid:
                task = i
        return task

    @classmethod
    def create(cls, data: SCreateTask):

        task = Task(
            uuid=uuid4(),
            status=TaskStatus.in_progress,
            compiler_name=data.compiler_name,
            program=escape_code_for_json(data.program),
            result=None,
        )
        tasks.append(task)
        send_message(
            {
                "id": str(task.uuid),
                "code": task.program,
                "compiler": task.compiler_name,
            }
        )
        return task

    @classmethod
    def commit(cls, id: UUID, result: Result):
        task = cls.get_task(id)
        if task is None:
            raise TaskNotFoundError()
        task.result = result
        task.status = TaskStatus.ready

    @classmethod
    def get_status(cls, uuid: UUID):
        task = cls.get_task(uuid)
        if not task:
            raise TaskNotFoundError
        return task.status

    @classmethod
    def get_result(cls, uuid: UUID):
        task = cls.get_task(uuid)
        if not task:
            raise TaskNotFoundError
        return task.result
