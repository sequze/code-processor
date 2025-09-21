from fastapi import APIRouter
from fastapi import BackgroundTasks, Form
from pydantic import BaseModel

from services.tasks import TasksService, SCreateTask
from uuid import UUID
from .exceptions import Task404

from services.tasks.service import TaskNotFoundError
from ..dependencies import CurrentUserDep

service = TasksService
router = APIRouter()

@router.post("/task", status_code=201)
async def create_task(
    background_tasks: BackgroundTasks,
    user: CurrentUserDep,
    data: SCreateTask,
):
    task = service.create(
        data)
    background_tasks.add_task(service.process_task, task.uuid)
    return {"task_id": task.uuid}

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