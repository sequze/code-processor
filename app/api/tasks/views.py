from fastapi import APIRouter
from fastapi import BackgroundTasks, Form
from services.tasks import TasksService, SCreateTask
from uuid import UUID
from .exceptions import Task404

from services.tasks.service import TaskNotFoundError

service = TasksService
router = APIRouter()

@router.post("/task", status_code=201)
async def create_task(
    background_tasks: BackgroundTasks,
    compiler_name: str = Form(...),
    program: str = Form(...),
):
    task = service.create(
        SCreateTask(
            compiler_name=compiler_name,
            program=program
        ))
    background_tasks.add_task(service.process_task, task.uuid)
    return {"task_id": task.uuid}

@router.get("/status/{task_id}")
async def get_task_status(
        task_id: UUID,
):
    try:
        status = service.get_status(task_id)
        return {"status": status}
    except TaskNotFoundError:
        raise Task404()

@router.get("/result/{task_id}")
async def get_task_result(
        task_id: UUID,
):
    try:
        res = service.get_result(task_id)
        return {"result": res}
    except TaskNotFoundError:
        raise Task404()