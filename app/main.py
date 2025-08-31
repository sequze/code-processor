from fastapi import FastAPI
import uvicorn
from api import router as api_router
app = FastAPI()

app.include_router(api_router)

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", reload=True)