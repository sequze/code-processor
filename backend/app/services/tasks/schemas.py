from pydantic import BaseModel

class STask(BaseModel):
    compiler_name: str
    program: str


class SCreateTask(STask):
    pass

