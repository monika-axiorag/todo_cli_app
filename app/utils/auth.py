# app/core/auth.py

import os
import jwt
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any

from passlib.context import CryptContext
from app.utils.logger import logger

# =====================================================
# Password Hashing
# =====================================================

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# =====================================================
# JWT Configuration
# =====================================================

SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1")
)

REFRESH_TOKEN_EXPIRE_DAYS = int(
    os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7")
)

# =====================================================
# Password Utilities
# =====================================================


def hash_password(password: str) -> str:
    """
    Hash plain password using bcrypt.
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify plain password against hashed password.
    """
    return pwd_context.verify(plain_password, hashed_password)


# =====================================================
# Internal Token Builder
# =====================================================


def _create_token(
    payload: Dict[str, Any],
    expires_delta: timedelta,
) -> str:
    """
    Generic JWT token creator.
    """
    expire = datetime.now(timezone.utc) + expires_delta

    to_encode = payload.copy()
    to_encode.update({"exp": expire})

    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


# =====================================================
# Access Token
# =====================================================


def create_access_token(
    user_id: int,
    username: str,
    expires_delta: Optional[timedelta] = None,
) -> str:
    """
    Create short-lived access token.
    """

    if expires_delta is None:
        expires_delta = timedelta(
            minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        )

    payload = {
        "sub": str(user_id),
        "username": username,
        "type": "access",
    }

    try:
        token = _create_token(payload, expires_delta)

        logger.info(
            f"AUTH: Access token created | user_id={user_id}"
        )

        return token

    except Exception as e:
        logger.error(
            f"AUTH: Failed to create access token | error={str(e)}"
        )
        raise


# =====================================================
# Refresh Token
# =====================================================


def create_refresh_token(
    user_id: int,
    username: str,
    expires_delta: Optional[timedelta] = None,
) -> str:
    """
    Create long-lived refresh token.
    """

    if expires_delta is None:
        expires_delta = timedelta(
            days=REFRESH_TOKEN_EXPIRE_DAYS
        )

    payload = {
        "sub": str(user_id),
        "username": username,
        "type": "refresh",
    }

    try:
        token = _create_token(payload, expires_delta)

        logger.info(
            f"AUTH: Refresh token created | user_id={user_id}"
        )

        return token

    except Exception as e:
        logger.error(
            f"AUTH: Failed to create refresh token | error={str(e)}"
        )
        raise


# =====================================================
# Decode Token
# =====================================================


def decode_token(token: str) -> Optional[dict]:
    """
    Decode any JWT token.
    Returns payload or None.
    """

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )

        logger.info(
            f"AUTH: Token decoded | user_id={payload.get('sub')}"
        )

        return payload

    except jwt.ExpiredSignatureError:
        logger.warning("AUTH: Token expired")
        return None

    except jwt.InvalidTokenError as e:
        logger.error(
            f"AUTH: Invalid token | error={str(e)}"
        )
        return None


# =====================================================
# Specific Validators
# =====================================================


def decode_access_token(token: str) -> Optional[dict]:
    """
    Decode only access token.
    """

    payload = decode_token(token)

    if payload and payload.get("type") == "access":
        return payload

    logger.warning("AUTH: Invalid access token type")
    return None


def decode_refresh_token(token: str) -> Optional[dict]:
    """
    Decode only refresh token.
    """

    payload = decode_token(token)

    if payload and payload.get("type") == "refresh":
        return payload

    logger.warning("AUTH: Invalid refresh token type")
    return None