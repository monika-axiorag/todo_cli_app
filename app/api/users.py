from fastapi import Request

from fastapi import APIRouter, Depends, HTTPException
from typing import List
from sqlalchemy.orm import Session
from app.schemas.task import UserCreate, UserResponse, UserWithTasks
from app.services import user_service
from app.db.session import get_db
from app.utils.logger import logger
from app.utils.rate_limiter import limiter, RATE_LIMIT

router = APIRouter()

@router.post("/", response_model=UserResponse)
@limiter.limit(RATE_LIMIT)
def create_user(request: Request,user: UserCreate, db: Session = Depends(get_db)):
    """Create a new user."""
    try:
        logger.info(f"USER API: Creating user | username={user.username}")
        existing_user = user_service.get_user_by_username(db, user.username)
        if existing_user:
            raise HTTPException(status_code=400, detail="Username already exists")

        existing_email = db.query(user_service.User).filter(user_service.User.email == user.email).first()
        if existing_email:
            raise HTTPException(status_code=400, detail="Email already exists")

        created_user = user_service.create_user(db, user)
        logger.info(f"USER API: User created | id={created_user.id}")
        return UserResponse.from_orm(created_user)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"USER API: Failed to create user | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create user")

@router.get("/{user_id}", response_model=UserWithTasks)
@limiter.limit(RATE_LIMIT)
def get_user(request: Request,user_id: str, db: Session = Depends(get_db)):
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
