from fastapi import FastAPI, Request  # Import FastAPI for building the web app
import uvicorn  # Import uvicorn for running the ASGI server
from fastapi.middleware.cors import CORSMiddleware  # Import CORS middleware for cross-origin requests
from fastapi.middleware.trustedhost import TrustedHostMiddleware  # Import trusted host middleware (though not used here)
from slowapi import Limiter, _rate_limit_exceeded_handler  # Import rate limiter and exception handler from slowapi
from slowapi.util import get_remote_address  # Import utility to get client IP for rate limiting
from slowapi.errors import RateLimitExceeded  # Import rate limit exceeded exception
from slowapi.middleware import SlowAPIMiddleware  # Import slowapi middleware for rate limiting
from starlette.middleware.base import BaseHTTPMiddleware  # Import base class for custom middleware
import time  # Import time for measuring request duration
import os  # Import os for environment variable access
from collections import defaultdict
from app.api.tasks import router as task_router  # Import file-based task API router
from app.api.tasks_db import router as task_db_router  # Import DB-based task API router
from app.api.auth import router as auth_router  # Import authentication API router
from app.utils.logger import logger  # Import custom logger for logging events
from app.db.session import engine  # Import database engine
from app.models.task import Task  # Import Task model
from app.models.user import User  # Import User model
from app.db.base import Base  # Import base class for SQLAlchemy models
from dotenv import load_dotenv
load_dotenv()
# Ensure database schema exists before table creation.
with engine.begin() as conn:
    conn.exec_driver_sql("CREATE SCHEMA IF NOT EXISTS todo")  # Create 'todo' schema if it doesn't exist

# Rate limiting setup
limiter = Limiter(key_func=get_remote_address, default_limits=[os.getenv("RATE_LIMIT", "100/hour")])  # Initialize rate limiter with IP-based key and default limit

# Custom logging middleware
class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start_time = time.time()  # Record start time
        response = await call_next(request)  # Process the request
        process_time = time.time() - start_time  # Calculate processing time
        logger.info(f"REQUEST: {request.method} {request.url} - Status: {response.status_code} - Time: {process_time:.4f}s - IP: {request.client.host}")  # Log request details
        return response  # Return the response

# Security headers middleware
class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)  # Process the request
        response.headers["X-Content-Type-Options"] = "nosniff"  # Prevent MIME type sniffing
        response.headers["X-Frame-Options"] = "DENY"  # Prevent clickjacking
        response.headers["X-XSS-Protection"] = "1; mode=block"  # Enable XSS protection
        return response  # Return the response

app = FastAPI(title="Todo CLI + API")  # Create FastAPI app instance

# Attach limiter to app state for SlowAPIMiddleware
app.state.limiter = limiter

# Add middleware
app.add_middleware(SlowAPIMiddleware)  # Add rate limiting middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)  # Add CORS middleware
app.add_middleware(LoggingMiddleware)  # Add custom logging middleware
app.add_middleware(SecurityHeadersMiddleware)  # Add security headers middleware

# Rate limiting exception handler
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)  # Add handler for rate limit exceptions

app.include_router(task_router, prefix="/tasks/file", tags=["File Tasks"])  # Include file-based task router
app.include_router(auth_router, prefix="/auth", tags=["Authentication"])  # Include authentication router
app.include_router(task_db_router, prefix="/tasks/db", tags=["DB Tasks"])  # Include DB-based task router
request_counter = defaultdict(int)


@app.middleware("http")
async def count_hits(request: Request, call_next):
    ip = get_remote_address(request)

    request_counter[ip] += 1

    response = await call_next(request)

    # optional headers
    response.headers["X-Total-Hits"] = str(request_counter[ip])
    response.headers["X-Remaining-Hits"] = str(
        max(0, 100 - request_counter[ip])
    )

    return response

@app.on_event("startup")
def on_startup():
    """
    Event triggered when the FastAPI application starts.

    Used for initializing resources, logging startup, etc.
    """
    logger.info("APP: FastAPI application starting up")  # Log app startup


@app.on_event("shutdown")
def on_shutdown():
    """
    Event triggered when the FastAPI application shuts down.

    Used for cleanup activities.
    """
    logger.info("APP: FastAPI application shutting down")  # Log app shutdown


def start():
    """
    Entry point to start the FastAPI server.

    This function is used by CLI (start-api) to launch the API server.

    Raises:
        Exception: If server fails to start.
    """
    try:
        logger.info("APP: Starting FastAPI server on http://127.0.0.1:8000")  # Log server start

        uvicorn.run(  # Run the server
            "app.main:app",  # App module
            host="127.0.0.1",  # Host
            port=8000,  # Port
            reload=True  # Enable reload for development
        )

    except Exception as e:
        logger.error(f"APP: Failed to start server | error={str(e)}")  # Log error
        raise  # Re-raise exception
