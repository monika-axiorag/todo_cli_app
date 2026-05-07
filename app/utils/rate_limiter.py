import os

from fastapi import Request
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.utils.auth import decode_access_token

RATE_LIMIT = os.getenv("RATE_LIMIT", "100/hour")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")


def get_user_id(request: Request):
    auth_header = request.headers.get("Authorization")

    if not auth_header:
        return "anonymous"

    if not auth_header.startswith("Bearer "):
        return "anonymous"

    token = auth_header.replace("Bearer ", "")

    payload = decode_access_token(token)

    if not payload:
        return "anonymous"

    user_id = payload.get("sub")

    if not user_id:
        return "anonymous"

    return f"user:{user_id}"


limiter = Limiter(
    key_func=get_user_id,
    default_limits=[RATE_LIMIT],
    storage_uri=REDIS_URL,
)


def init_rate_limiter(app):
    app.state.limiter = limiter
    app.add_middleware(SlowAPIMiddleware)
    app.add_exception_handler(
        RateLimitExceeded,
        _rate_limit_exceeded_handler
    )
