# app/api/auth.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.schemas.task import (
    UserCreate,
    UserResponse,
    UserLogin,
    TokenResponse,
    UserWithTasks,
    UserStats,
)

from app.services import user_service
from app.db.session import get_db
from app.utils.logger import logger

from app.utils.auth import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_access_token,
    decode_refresh_token,
)

from app.models.task import UserTask

router = APIRouter()

# =====================================================
# REGISTER
# =====================================================


@router.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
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
            user=user,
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


@router.post("/login", response_model=dict)
def login(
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
# REFRESH TOKEN
# =====================================================


@router.post("/refresh", response_model=dict)
def refresh_token(
    refresh_token: str,
    db: Session = Depends(get_db),
):
    """
    Generate new access token using refresh token.
    """

    try:
        logger.info("AUTH: Refresh token request")

        payload = decode_refresh_token(refresh_token)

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
def verify_token(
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
# GET USER
# =====================================================


@router.get("/{user_id}", response_model=UserWithTasks)
def get_user(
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


# =====================================================
# USER STATS
# =====================================================


@router.get("/{user_id}/stats", response_model=UserStats)
def get_user_stats(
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