import os

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.extension import Limiter as SlowLimiter
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address
from limits.storage import RedisStorage
RATE_LIMIT = os.getenv("RATE_LIMIT", "100/hour")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

storage = RedisStorage(REDIS_URL)

limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[RATE_LIMIT],
    storage_uri=REDIS_URL,
)


def init_rate_limiter(app):
    """Initialize SlowAPI rate limiting for the FastAPI app."""
    app.state.limiter = limiter
    # SlowLimiter(app=app)
    app.add_middleware(SlowAPIMiddleware)
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
