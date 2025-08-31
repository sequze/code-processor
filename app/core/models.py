from pydantic import BaseModel
from uuid import UUID
from enum import Enum

class TaskStatus(str, Enum):
    in_progress = "in_progress"
    ready = "ready"

class Task(BaseModel):
    uuid: UUID
    status: TaskStatus
    compiler_name: str
    program: str
    result: str | None
