from fastapi import APIRouter, HTTPException, status

from services.tasks import TasksService, SCreateTask
from .exceptions import Task404

from services.tasks.service import TaskNotFoundError
from ..dependencies import CurrentUserDep

service = TasksService
router = APIRouter()


@router.post("/task", status_code=201)
async def create_task(
    user: CurrentUserDep,
    data: SCreateTask,
):
    id = await service.create(data)
    return {"task_id": id}


# @router.post("/task/commit/{task_id}", status_code=204)
# async def commit_task(
#     task_id: int,
#     result: Result,
# ):
#     try:
#         service.commit(task_id, result)
#     except TaskNotFoundError:
#         raise Task404()


@router.get("/status/{task_id}")
async def get_task_status(
    task_id: int,
    user: CurrentUserDep,
):
    try:
        status = await service.get_status(task_id)
        return {"status": status}
    except TaskNotFoundError:
        raise Task404()


@router.get("/result/{task_id}")
async def get_task_result(
    task_id: int,
    user: CurrentUserDep,
):
    try:
        res = await service.get_result(task_id)
        return {"result": res}
    except TaskNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Result not found",
        )
