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
    id: int
    status: TaskStatus
    compiler_name: str
    program: str


class User(BaseModel):
    id: int
    login: str
    password_hash: str


class Session(BaseModel):
    user_id: int
    session_id: UUID
