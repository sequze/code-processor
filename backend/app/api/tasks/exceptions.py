from fastapi import HTTPException

class Task404(HTTPException):
    def __init__(
            self,
            status_code: int = 404,
            detail: str = "Task not found",
    ):
        super().__init__(status_code, detail)