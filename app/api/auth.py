# app/api/auth.py

import secrets

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import Request
from app.schemas.task import (
    UserCreate,
    UserResponse,
    UserLogin,
    OAuthResponse,
    UserWithTasks,
    UserStats,
)

from app.services import user_service
from app.db.session import get_db
from app.utils.logger import logger
from app.utils.rate_limiter import limiter, RATE_LIMIT

from app.utils.auth import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_access_token,
    decode_refresh_token,
    get_google_auth_url,
    exchange_google_code_for_tokens,
    get_google_user_info,
)

from app.models.task import UserTask

router = APIRouter()

# =====================================================
# REGISTER
# =====================================================


@router.post("/register", response_model=UserResponse)
@limiter.limit(RATE_LIMIT)
def register(request: Request,user: UserCreate, db: Session = Depends(get_db)):
    """
    Register new user.
    """
    try:
        logger.info(
            f"AUTH: Registration attempt | username={user.username}"
        )

        existing_user = user_service.get_user_by_username(
            db, user.username
        )

        if existing_user:
            raise HTTPException(
                status_code=400,
                detail="Username already exists",
            )

        existing_email = (
            db.query(user_service.User)
            .filter(
                user_service.User.email == user.email
            )
            .first()
        )

        if existing_email:
            raise HTTPException(
                status_code=400,
                detail="Email already exists",
            )

        hashed_password = hash_password(user.password)

        created_user = user_service.create_user(
            db=db,
            user_data=user,
            hashed_password=hashed_password,
        )

        logger.info(
            f"AUTH: Registration success | user_id={created_user.id}"
        )

        return created_user

    except HTTPException:
        raise

    except Exception as e:
        logger.error(
            f"AUTH: Registration failed | error={str(e)}"
        )
        raise HTTPException(
            status_code=500,
            detail="Registration failed",
        )


# =====================================================
# LOGIN
# =====================================================


@router.post("/login", response_model=OAuthResponse)
@limiter.limit(RATE_LIMIT)
def login(
    request: Request,
    credentials: UserLogin,
    db: Session = Depends(get_db),
):
    """
    Login user and return access + refresh token.
    """
    try:
        logger.info(
            f"AUTH: Login attempt | username={credentials.username}"
        )

        user = user_service.get_user_by_username(
            db,
            credentials.username,
        )

        if not user:
            raise HTTPException(
                status_code=401,
                detail="Invalid username or password",
            )

        if not verify_password(
            credentials.password,
            user.password_hash,
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid username or password",
            )

        access_token = create_access_token(
            user.id,
            user.username,
        )

        refresh_token = create_refresh_token(
            user.id,
            user.username,
        )

        logger.info(
            f"AUTH: Login success | user_id={user.id}"
        )

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": UserResponse.from_orm(user),
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(
            f"AUTH: Login failed | error={str(e)}"
        )
        raise HTTPException(
            status_code=500,
            detail="Login failed",
        )


# =====================================================
# GOOGLE LOGIN
# =====================================================


@router.get("/google/login")
def google_login():
    """
    Redirect user to Google OAuth consent page.
    """
    try:
        state = secrets.token_urlsafe(16)
        auth_url = get_google_auth_url(state)
        return RedirectResponse(auth_url)

    except Exception as e:
        logger.error(
            f"AUTH: Google login redirect failed | error={str(e)}"
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to start Google OAuth",
        )


@router.get("/google/callback")
@limiter.limit(RATE_LIMIT)
def google_callback(
    request: Request,
    code: str,
    db: Session = Depends(get_db),
):
    try:
        token_data = exchange_google_code_for_tokens(code)

        user_info = get_google_user_info(
            token_data["access_token"]
        )

        if not user_info:
            raise HTTPException(
                status_code=400,
                detail="Failed to fetch Google user info",
            )

        email = user_info.get("email")

        if not email:
            raise HTTPException(
                status_code=400,
                detail="Google email not found",
            )

        if not user_info.get("email_verified", False):
            raise HTTPException(
                status_code=400,
                detail="Google email not verified",
            )

        user = user_service.get_user_by_email(
            db,
            email,
        )

        if not user:
            username = email.split("@")[0]
            random_password = secrets.token_urlsafe(32)

            user = user_service.create_user(
                db=db,
                user_data=UserCreate(
                    username=username,
                    email=email,
                    password=random_password,
                ),
                hashed_password=hash_password(
                    random_password
                ),
            )

        access_token = create_access_token(
            user.id,
            user.username,
        )

        refresh_token = create_refresh_token(
            user.id,
            user.username,
        )

        return RedirectResponse(
    url=f"http://localhost:5173/oauth-success?access_token={access_token}&refresh_token={refresh_token}&user_id={user.id}&username={user.username}"
)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Google OAuth failed",
        )

# =====================================================
# REFRESH TOKEN
# =====================================================


@router.post("/refresh", response_model=dict)
@limiter.limit(RATE_LIMIT)
def refresh_token(
    request: Request,
    refresh_token: str,
    db: Session = Depends(get_db),
):
    """
    Generate new access token using refresh token.
    """
    try:
        logger.info("AUTH: Refresh token request")

        payload = decode_refresh_token(
            refresh_token
        )

        if not payload:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired refresh token",
            )

        user_id = int(payload["sub"])

        user = user_service.get_user_by_id(
            db,
            user_id,
        )

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found",
            )

        new_access_token = create_access_token(
            user.id,
            user.username,
        )

        logger.info(
            f"AUTH: Access token refreshed | user_id={user.id}"
        )

        return {
            "access_token": new_access_token,
            "token_type": "bearer",
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.error(
            f"AUTH: Refresh failed | error={str(e)}"
        )

        raise HTTPException(
            status_code=500,
            detail="Refresh failed",
        )


# =====================================================
# VERIFY TOKEN
# =====================================================


@router.get("/verify", response_model=UserResponse)
@limiter.limit(RATE_LIMIT)
def verify_token(
    request: Request,
    token: str,
    db: Session = Depends(get_db),
):
    """
    Verify access token.
    """
    try:
        payload = decode_access_token(token)

        if not payload:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired token",
            )

        user_id = int(payload["sub"])

        user = user_service.get_user_by_id(
            db,
            user_id,
        )

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found",
            )

        return user

    except HTTPException:
        raise

    except Exception as e:
        logger.error(
            f"AUTH: Verify failed | error={str(e)}"
        )

        raise HTTPException(
            status_code=401,
            detail="Invalid token",
        )


# =====================================================
# USER STATS
# =====================================================


@router.get("/{user_id}/stats", response_model=UserStats)
@limiter.limit(RATE_LIMIT)
def get_user_stats(
    request: Request,
    user_id: int,
    db: Session = Depends(get_db),
):
    """
    Get task stats of user.
    """
    try:
        user = user_service.get_user_by_id(
            db,
            user_id,
        )

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found",
            )

        total_tasks = db.query(
            func.count(UserTask.id)
        ).filter(
            UserTask.user_id == user_id
        ).scalar()

        completed_tasks = db.query(
            func.count(UserTask.id)
        ).filter(
            UserTask.user_id == user_id,
            UserTask.completed == True,
        ).scalar()

        pending_tasks = total_tasks - completed_tasks

        return UserStats(
            user_id=user_id,
            total_tasks=total_tasks,
            completed_tasks=completed_tasks,
            pending_tasks=pending_tasks,
        )

    except HTTPException:
        raise

    except Exception as e:
        logger.error(
            f"USER API: Stats failed | error={str(e)}"
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to fetch stats",
        )


# =====================================================
# GET USER
# =====================================================


@router.get("/{user_id}", response_model=UserWithTasks)
@limiter.limit(RATE_LIMIT)
def get_user(
    request: Request,
    user_id: int,
    db: Session = Depends(get_db),
):
    """
    Get user with tasks.
    """
    try:
        user = user_service.get_user_with_tasks(
            db,
            user_id,
        )

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found",
            )

        return user

    except HTTPException:
        raise

    except Exception as e:
        logger.error(
            f"USER API: Fetch failed | error={str(e)}"
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to fetch user",
        )