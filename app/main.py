from fastapi import FastAPI, Request
import uvicorn
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
import time
import os
from collections import defaultdict

from app.api.tasks import router as task_router
from app.api.tasks_db import router as task_db_router
from app.api.auth import router as auth_router
from app.utils.logger import logger
from app.db.session import engine
from app.models.task import Task
from app.models.user import User
from app.db.base import Base
from dotenv import load_dotenv

from app.utils.rate_limiter import (
    init_rate_limiter,
    get_user_id
)

load_dotenv()

# Ensure database schema exists before table creation.
with engine.begin() as conn:
    conn.exec_driver_sql(
        "CREATE SCHEMA IF NOT EXISTS todo"
    )


# Custom logging middleware
class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start_time = time.time()

        response = await call_next(request)

        process_time = time.time() - start_time

        logger.info(
            f"REQUEST: {request.method} "
            f"{request.url} - "
            f"Status: {response.status_code} - "
            f"Time: {process_time:.4f}s - "
            f"IP: {request.client.host}"
        )

        return response


# Security headers middleware
class SecurityHeadersMiddleware(
    BaseHTTPMiddleware
):
    async def dispatch(self, request, call_next):
        response = await call_next(request)

        response.headers[
            "X-Content-Type-Options"
        ] = "nosniff"

        response.headers[
            "X-Frame-Options"
        ] = "DENY"

        response.headers[
            "X-XSS-Protection"
        ] = "1; mode=block"

        return response


app = FastAPI(title="Todo CLI + API")

# Initialize rate limiter
init_rate_limiter(app)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(LoggingMiddleware)

app.add_middleware(
    SecurityHeadersMiddleware
)

# Routers
app.include_router(
    task_router,
    prefix="/tasks/file",
    tags=["File Tasks"]
)

app.include_router(
    auth_router,
    prefix="/auth",
    tags=["Authentication"]
)

app.include_router(
    task_db_router,
    prefix="/tasks/db",
    tags=["DB Tasks"]
)

# Request counter
request_counter = defaultdict(int)


@app.middleware("http")
async def count_hits(
    request: Request,
    call_next
):
    user = get_user_id(request)

    request_counter[user] += 1

    response = await call_next(request)

    response.headers[
        "X-Total-Hits"
    ] = str(request_counter[user])

    response.headers[
        "X-Remaining-Hits"
    ] = str(
        max(
            0,
            100 - request_counter[user]
        )
    )

    return response


@app.on_event("startup")
def on_startup():
    logger.info(
        "APP: FastAPI application starting up"
    )


@app.on_event("shutdown")
def on_shutdown():
    logger.info(
        "APP: FastAPI application shutting down"
    )


def start():
    try:
        logger.info(
            "APP: Starting FastAPI server on "
            "http://127.0.0.1:8000"
        )

        uvicorn.run(
            "app.main:app",
            host="127.0.0.1",
            port=8000,
            reload=True
        )

    except Exception as e:
        logger.error(
            f"APP: Failed to start server | "
            f"error={str(e)}"
        )

        raise