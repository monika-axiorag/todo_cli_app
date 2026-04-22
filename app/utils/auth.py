import jwt
from datetime import datetime, timedelta
from typing import Optional
from passlib.context import CryptContext
import os
from app.utils.logger import logger

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT settings
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(user_id: int, username: str, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    if expires_delta is None:
        expires_delta = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    expire = datetime.utcnow() + expires_delta
    to_encode = {"sub": str(user_id), "username": username, "exp": expire}
    
    try:
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        logger.info(f"AUTH: JWT token created for user_id={user_id}")
        return encoded_jwt
    except Exception as e:
        logger.error(f"AUTH: Failed to create JWT token | error={str(e)}")
        raise


def decode_token(token: str) -> Optional[dict]:
    """Decode a JWT token and return payload."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        logger.info(f"AUTH: JWT token decoded successfully | user_id={payload.get('sub')}")
        return payload
    except jwt.ExpiredSignatureError:
        logger.warning("AUTH: JWT token expired")
        return None
    except jwt.InvalidTokenError as e:
        logger.error(f"AUTH: Invalid JWT token | error={str(e)}")
        return None
