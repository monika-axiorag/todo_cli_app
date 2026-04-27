from typing import List, Optional
from sqlalchemy.orm import Session
from app.schemas.task import UserCreate, UserResponse, UserWithTasks
from app.models.user import User
from app.utils.logger import logger
from app.utils.auth import hash_password, verify_password


def create_user(db: Session, user_data: UserCreate, hashed_password: str = None) -> User:
    """Create a new user with hashed password."""
    logger.info(f"USER SERVICE: Creating user | username={user_data.username}")
    if hashed_password is None:
        hashed_password = hash_password(user_data.password)
    
    user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=hashed_password
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.info(f"USER SERVICE: User created | id={user.id}, username={user.username}")
    return user


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    """Get user by ID."""
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    """Get user by username."""
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Get user by email."""
    return db.query(User).filter(User.email == email).first()


def get_user_with_tasks(db: Session, user_id: int) -> Optional[UserWithTasks]:
    """Get user with their tasks."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return None
    return UserWithTasks.from_orm(user)


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    """Authenticate user with username and password."""
    user = get_user_by_username(db, username)
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user
