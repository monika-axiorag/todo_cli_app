# app/utils/auth.py

import json
import os
import urllib.parse
import urllib.request
import jwt
from dotenv import load_dotenv
load_dotenv()
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any

from passlib.context import CryptContext
from app.utils.logger import logger

# =====================================================
# PASSWORD HASHING
# =====================================================

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
)

# =====================================================
# JWT CONFIG
# =====================================================

SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise ValueError("SECRET_KEY not configured")

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)

REFRESH_TOKEN_EXPIRE_DAYS = int(
    os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7")
)

# =====================================================
# GOOGLE OAUTH CONFIG
# =====================================================

GOOGLE_CLIENT_ID = os.getenv(
    "GOOGLE_CLIENT_ID", ""
)

GOOGLE_CLIENT_SECRET = os.getenv(
    "GOOGLE_CLIENT_SECRET", ""
)

GOOGLE_REDIRECT_URI = os.getenv(
    "GOOGLE_REDIRECT_URI",
    "http://127.0.0.1:8000/auth/google/callback",
)

GOOGLE_OAUTH_AUTHORIZE_URL = (
    "https://accounts.google.com/o/oauth2/v2/auth"
)

GOOGLE_OAUTH_TOKEN_URL = (
    "https://oauth2.googleapis.com/token"
)

GOOGLE_USERINFO_URL = (
    "https://openidconnect.googleapis.com/v1/userinfo"
)

GOOGLE_OAUTH_SCOPE = (
    "openid email profile"
)

# =====================================================
# PASSWORD FUNCTIONS
# =====================================================


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    return pwd_context.verify(
        plain_password,
        hashed_password,
    )


# =====================================================
# INTERNAL JWT BUILDER
# =====================================================


def _create_token(
    payload: Dict[str, Any],
    expires_delta: timedelta,
) -> str:
    expire = (
        datetime.now(timezone.utc)
        + expires_delta
    )

    to_encode = payload.copy()
    to_encode["exp"] = expire

    return jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM,
    )


# =====================================================
# ACCESS TOKEN
# =====================================================


def create_access_token(
    user_id: int,
    username: str,
    expires_delta: Optional[timedelta] = None,
) -> str:

    if expires_delta is None:
        expires_delta = timedelta(
            minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        )

    payload = {
        "sub": str(user_id),
        "username": username,
        "type": "access",
    }

    token = _create_token(
        payload,
        expires_delta,
    )

    logger.info(
        f"AUTH: Access token created | user_id={user_id}"
    )

    return token


# =====================================================
# REFRESH TOKEN
# =====================================================


def create_refresh_token(
    user_id: int,
    username: str,
    expires_delta: Optional[timedelta] = None,
) -> str:

    if expires_delta is None:
        expires_delta = timedelta(
            days=REFRESH_TOKEN_EXPIRE_DAYS
        )

    payload = {
        "sub": str(user_id),
        "username": username,
        "type": "refresh",
    }

    token = _create_token(
        payload,
        expires_delta,
    )

    logger.info(
        f"AUTH: Refresh token created | user_id={user_id}"
    )

    return token


# =====================================================
# TOKEN DECODER
# =====================================================


def decode_token(
    token: str,
) -> Optional[dict]:

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )

        return payload

    except jwt.ExpiredSignatureError:
        logger.warning("AUTH: Token expired")
        return None

    except jwt.InvalidTokenError:
        logger.warning("AUTH: Invalid token")
        return None


def decode_access_token(
    token: str,
) -> Optional[dict]:

    payload = decode_token(token)

    if payload and payload.get("type") == "access":
        return payload

    return None


def decode_refresh_token(
    token: str,
) -> Optional[dict]:

    payload = decode_token(token)

    if payload and payload.get("type") == "refresh":
        return payload

    return None


# =====================================================
# GOOGLE LOGIN URL
# =====================================================


def get_google_auth_url(
    state: Optional[str] = None,
) -> str:

    if not GOOGLE_CLIENT_ID:
        raise ValueError(
            "GOOGLE_CLIENT_ID missing"
        )

    params = {
        "client_id": GOOGLE_CLIENT_ID,
        "redirect_uri": GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": GOOGLE_OAUTH_SCOPE,
        "access_type": "offline",
        "prompt": "consent",
        "include_granted_scopes": "true",
    }

    if state:
        params["state"] = state

    return (
        f"{GOOGLE_OAUTH_AUTHORIZE_URL}?"
        f"{urllib.parse.urlencode(params)}"
    )


# =====================================================
# EXCHANGE CODE FOR TOKEN
# =====================================================


def exchange_google_code_for_tokens(
    code: str,
) -> Dict[str, Any]:

    payload = urllib.parse.urlencode({
        "code": code,
        "client_id": GOOGLE_CLIENT_ID,
        "client_secret": GOOGLE_CLIENT_SECRET,
        "redirect_uri": GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code",
    }).encode()

    request = urllib.request.Request(
        GOOGLE_OAUTH_TOKEN_URL,
        data=payload,
        headers={
            "Content-Type":
            "application/x-www-form-urlencoded"
        },
    )

    try:
        with urllib.request.urlopen(
            request,
            timeout=15,
        ) as response:

            data = json.loads(
                response.read().decode()
            )

            logger.info(
                "AUTH: Google token exchange success"
            )

            return data

    except Exception as e:
        logger.error(
            f"AUTH: Google token exchange failed | {str(e)}"
        )
        raise


# =====================================================
# FETCH GOOGLE USER INFO
# =====================================================


def get_google_user_info(
    access_token: str,
) -> Optional[Dict[str, Any]]:

    request = urllib.request.Request(
        GOOGLE_USERINFO_URL,
        headers={
            "Authorization":
            f"Bearer {access_token}"
        },
    )

    try:
        with urllib.request.urlopen(
            request,
            timeout=15,
        ) as response:

            return json.loads(
                response.read().decode()
            )

    except Exception as e:
        logger.error(
            f"AUTH: Failed Google user info | {str(e)}"
        )

        return None