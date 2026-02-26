from fastapi import FastAPI
import uvicorn
from starlette.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator
from api import router as api_router
from core.config import configure_logging

configure_logging(10)
app = FastAPI()

app.include_router(api_router)

origins = [
    "http://localhost.tiangolo.com",
    "https://localhost.tiangolo.com",
    "http://localhost",
    "http://localhost:8080",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


Instrumentator().instrument(app).expose(app)


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", reload=True)
