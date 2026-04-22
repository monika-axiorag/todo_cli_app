import json
import os
from typing import Dict, Optional
from app.utils.auth import hash_password, verify_password
from app.utils.logger import logger

USERS_FILE = "data/users.json"


def load_users() -> Dict:
    """Load all users from JSON file."""
    try:
        if not os.path.exists(USERS_FILE):
            logger.info("FILE USER STORE: Users file not found, returning empty dict")
            return {}

        with open(USERS_FILE, "r") as f:
            content = f.read().strip()
            if not content:
                logger.warning("FILE USER STORE: Users file is empty")
                return {}

            data = json.loads(content)
            logger.info(f"FILE USER STORE: Loaded users | count={len(data)}")
            return data

    except json.JSONDecodeError:
        logger.error("FILE USER STORE: Corrupted JSON file, returning empty dict")
        return {}
    except Exception as e:
        logger.error(f"FILE USER STORE: Failed to load users | error={str(e)}")
        raise


def save_users(users: Dict) -> None:
    """Save all users to JSON file."""
    try:
        logger.info(f"FILE USER STORE: Saving users | count={len(users)}")
        os.makedirs(os.path.dirname(USERS_FILE), exist_ok=True)

        with open(USERS_FILE, "w") as f:
            json.dump(users, f, indent=4)

        logger.info("FILE USER STORE: Users saved successfully")
    except Exception as e:
        logger.error(f"FILE USER STORE: Failed to save users | error={str(e)}")
        raise


def get_user_by_id(user_id: int) -> Optional[Dict]:
    """Get user by ID."""
    users = load_users()
    return users.get(str(user_id))


def get_user_by_username(username: str) -> Optional[Dict]:
    """Get user by username."""
    users = load_users()
    for user in users.values():
        if user.get("username") == username:
            return user
    return None


def create_user(username: str, email: str, password: str) -> Dict:
    """Create a new user."""
    users = load_users()
    
    # Check if username exists
    if get_user_by_username(username):
        logger.warning(f"FILE USER STORE: Username already exists | username={username}")
        raise ValueError("Username already exists")
    
    # Generate next user ID
    user_id = max([int(uid) for uid in users.keys()], default=0) + 1
    
    new_user = {
        "id": user_id,
        "username": username,
        "email": email,
        "password_hash": hash_password(password),
    }
    
    users[str(user_id)] = new_user
    save_users(users)
    
    logger.info(f"FILE USER STORE: User created | user_id={user_id} | username={username}")
    return {**new_user}


def authenticate_user(username: str, password: str) -> Optional[Dict]:
    """Authenticate user with username and password."""
    user = get_user_by_username(username)
    if not user:
        logger.warning(f"FILE USER STORE: User not found | username={username}")
        return None
    
    if not verify_password(password, user.get("password_hash", "")):
        logger.warning(f"FILE USER STORE: Invalid password | username={username}")
        return None
    
    logger.info(f"FILE USER STORE: User authenticated | user_id={user['id']} | username={username}")
    return user
