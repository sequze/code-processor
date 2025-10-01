from pydantic import BaseModel
from uuid import UUID
from enum import Enum

class TaskStatus(str, Enum):
    in_progress = "in_progress"
    ready = "ready"

class Result(BaseModel):
    status: str
    error_message: str | None = None
    output: str

class Task(BaseModel):
    uuid: UUID
    status: TaskStatus
    compiler_name: str
    program: str
    result: Result | None

class User(BaseModel):
    id: UUID
    login: str
    password: str


class Session(BaseModel):
    user_id: UUID
    session_id: UUID
