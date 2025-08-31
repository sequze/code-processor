import time
from random import randint

from core.models import Task, TaskStatus
from services.tasks.schemas import SCreateTask
from uuid import uuid4, UUID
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
            program=data.program,
            result=None,
        )
        tasks.append(task)
        return task

    @classmethod
    def process_task(cls, uuid: UUID):
        task = cls.get_task(uuid)
        if not task: raise TaskNotFoundError
        time.sleep(10)
        result = randint(1, 100)
        task.status = TaskStatus.ready
        task.result = result
        return result

    @classmethod
    def get_status(cls, uuid: UUID):
        task = cls.get_task(uuid)
        if not task: raise TaskNotFoundError
        return task.status

    @classmethod
    def get_result(cls, uuid: UUID):
        task = cls.get_task(uuid)
        if not task: raise TaskNotFoundError
        return task.result