from fastapi import FastAPI
from app.api.tasks import router as task_router
import uvicorn

app = FastAPI(title="Todo CLI + API")

app.include_router(task_router, prefix="/tasks", tags=["Tasks"])


def start():
    """
    Entry point to start FastAPI server via uv script.
    """
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)