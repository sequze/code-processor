from fastapi import APIRouter
from fastapi import BackgroundTasks, Form
from pydantic import BaseModel

from services.tasks import TasksService, SCreateTask
from uuid import UUID
from .exceptions import Task404

from services.tasks.service import TaskNotFoundError
from ..dependencies import CurrentUserDep
from core.models import Result

service = TasksService
router = APIRouter()


@router.post("/task", status_code=201)
async def create_task(
    user: CurrentUserDep,
    data: SCreateTask,
):
    task = service.create(data)
    return {"task_id": task.uuid}


@router.post("/task/commit/{task_id}", status_code=204)
async def commit_task(
    task_id: UUID,
    result: Result,
):
    try:
        service.commit(task_id, result)
    except TaskNotFoundError:
        raise Task404()


@router.get("/status/{task_id}")
async def get_task_status(
    task_id: UUID,
    user: CurrentUserDep,
):
    try:
        status = service.get_status(task_id)
        return {"status": status}
    except TaskNotFoundError:
        raise Task404()


@router.get("/result/{task_id}")
async def get_task_result(
    task_id: UUID,
    user: CurrentUserDep,
):
    try:
        res = service.get_result(task_id)
        return {"result": res}
    except TaskNotFoundError:
        raise Task404()
