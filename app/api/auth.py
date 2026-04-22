from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.schemas.task import UserCreate, UserResponse, UserLogin, TokenResponse, UserWithTasks, UserStats
from app.services import user_service
from app.db.session import get_db
from app.utils.logger import logger
from app.utils.auth import hash_password, verify_password, create_access_token, decode_token
from app.models.task import Task,UserTask

router = APIRouter()


@router.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    """Register a new user."""
    try:
        logger.info(f"AUTH: User registration attempt | username={user.username}")
        
        # Check if username exists
        existing_user = user_service.get_user_by_username(db, user.username)
        if existing_user:
            logger.warning(f"AUTH: Username already exists | username={user.username}")
            raise HTTPException(status_code=400, detail="Username already exists")
        
        # Check if email exists
        existing_email = db.query(user_service.User).filter(user_service.User.email == user.email).first()
        if existing_email:
            logger.warning(f"AUTH: Email already exists | email={user.email}")
            raise HTTPException(status_code=400, detail="Email already exists")
        
        # Hash password and create user
        hashed_password = hash_password(user.password)
        created_user = user_service.create_user(db, UserCreate(
            username=user.username,
            email=user.email,
            password=user.password
        ), hashed_password)
        
        logger.info(f"AUTH: User registered successfully | user_id={created_user.id}")
        return UserResponse.from_orm(created_user)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"AUTH: Registration failed | error={str(e)}")
        raise HTTPException(status_code=500, detail="Registration failed")


@router.post("/login", response_model=TokenResponse)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """Login user and return JWT token."""
    try:
        logger.info(f"AUTH: Login attempt | username={credentials.username}")
        
        # Get user by username
        user = user_service.get_user_by_username(db, credentials.username)
        if not user:
            logger.warning(f"AUTH: User not found | username={credentials.username}")
            raise HTTPException(status_code=401, detail="Invalid username or password")
        
        # Verify password
        if not verify_password(credentials.password, user.password_hash):
            logger.warning(f"AUTH: Invalid password | username={credentials.username}")
            raise HTTPException(status_code=401, detail="Invalid username or password")
        
        # Create JWT token
        access_token = create_access_token(user.id, user.username)
        
        logger.info(f"AUTH: User logged in successfully | user_id={user.id}")
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse.from_orm(user)
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"AUTH: Login failed | error={str(e)}")
        raise HTTPException(status_code=500, detail="Login failed")


@router.get("/verify", response_model=UserResponse)
def verify_token(token: str, db: Session = Depends(get_db)):
    """Verify JWT token and return user info."""
    try:
        logger.info("AUTH: Token verification attempt")

        payload = decode_token(token)

        if not payload:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired token"
            )

        user_id = int(payload.get("sub"))

        user = user_service.get_user_by_id(db, user_id)

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        logger.info(f"AUTH: Token verified | user_id={user_id}")

        return user

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f"AUTH: Token verification failed | error={str(e)}")
        raise HTTPException(status_code=401, detail="Invalid token")

@router.get("/{user_id}", response_model=UserWithTasks)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get user with their tasks."""
    try:
        logger.info(f"USER API: Fetching user | id={user_id}")
        user = user_service.get_user_with_tasks(db, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        logger.info(f"USER API: User retrieved | id={user_id}")
        return user
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"USER API: Failed to fetch user | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch user")


@router.get("/{user_id}/stats", response_model=UserStats)
def get_user_stats(user_id: int, db: Session = Depends(get_db)):
    """Get user's task statistics."""
    try:
        logger.info(f"USER API: Fetching user stats | user_id={user_id}")

        user = user_service.get_user_by_id(db, user_id)

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        total_tasks = db.query(func.count(UserTask.id)).filter(
            UserTask.user_id == user_id
        ).scalar()

        completed_tasks = db.query(func.count(UserTask.id)).filter(
            UserTask.user_id == user_id,
            UserTask.completed == True
        ).scalar()

        pending_tasks = total_tasks - completed_tasks

        logger.info(
            f"USER API: User stats retrieved | "
            f"user_id={user_id}, total={total_tasks}, completed={completed_tasks}"
        )

        return UserStats(
            user_id=user_id,
            total_tasks=total_tasks,
            completed_tasks=completed_tasks,
            pending_tasks=pending_tasks
        )

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f"USER API: Failed to fetch user stats | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch user stats")