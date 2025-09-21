from typing import Annotated

from pydantic import BaseModel, NonNegativeInt, Field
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

class User(BaseModel):
    id: UUID
    login: str
    password: str


class Session(BaseModel):
    user_id: UUID
    session_id: UUID
