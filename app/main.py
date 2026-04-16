from fastapi import FastAPI
import uvicorn

from app.api.tasks import router as task_router
from app.api.tasks_db import router as task_db_router
from app.utils.logger import logger
from app.db.session import engine
from app.models.task import Task
from app.db.base import Base

# Ensure database schema exists before table creation.
with engine.begin() as conn:
    conn.exec_driver_sql("CREATE SCHEMA IF NOT EXISTS todo")

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Todo CLI + API")

app.include_router(task_router, prefix="/tasks/file", tags=["File Tasks"])
app.include_router(task_db_router, prefix="/tasks/db", tags=["DB Tasks"])


@app.on_event("startup")
def on_startup():
    """
    Event triggered when the FastAPI application starts.

    Used for initializing resources, logging startup, etc.
    """
    logger.info("APP: FastAPI application starting up")


@app.on_event("shutdown")
def on_shutdown():
    """
    Event triggered when the FastAPI application shuts down.

    Used for cleanup activities.
    """
    logger.info("APP: FastAPI application shutting down")


def start():
    """
    Entry point to start the FastAPI server.

    This function is used by CLI (`start-api`) to launch the API server.

    Raises:
        Exception: If server fails to start.
    """
    try:
        logger.info("APP: Starting FastAPI server on http://127.0.0.1:8000")

        uvicorn.run(
            "app.main:app",
            host="127.0.0.1",
            port=8000,
            reload=True
        )

    except Exception as e:
        logger.error(f"APP: Failed to start server | error={str(e)}")
        raise