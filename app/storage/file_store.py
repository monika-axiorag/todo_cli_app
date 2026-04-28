import json
import os
from typing import List, Dict, Optional

from app.utils.logger import logger

FILE_PATH = "data/tasks.json"


def load_data() -> Dict:
    """
    Load all data from JSON file.

    Returns:
        Dict: Data structure with users, tasks, and user_tasks.

    Behavior:
        - Returns empty structure if file does not exist
        - Returns empty structure if file is empty
        - Returns empty structure if JSON is corrupted
    """
    try:
        if not os.path.exists(FILE_PATH):
            logger.info("FILE STORAGE: Task file not found, returning empty structure")
            return {"tasks": {}, "user_tasks": {}}

        with open(FILE_PATH, "r") as f:
            content = f.read().strip()

            if not content:
                logger.warning("FILE STORAGE: Task file is empty")
                return {"tasks": {}, "user_tasks": {}}

            data = json.loads(content)

            logger.info(f"FILE STORAGE: Loaded data | tasks={len(data.get('tasks', {}))} | user_tasks={len(data.get('user_tasks', {}))}")
            return data

    except json.JSONDecodeError:
        logger.error("FILE STORAGE: Corrupted JSON file, returning empty structure")
        return {"tasks": {}, "user_tasks": {}}

    except Exception as e:
        logger.error(f"FILE STORAGE: Failed to load data | error={str(e)}")
        raise


def save_data(data: Dict) -> None:
    """
    Save all data to JSON file.

    Args:
        data (Dict): Data structure with tasks and user_tasks.

    Raises:
        Exception: If writing to file fails.
    """
    try:
        logger.info(f"FILE STORAGE: Saving data | tasks={len(data.get('tasks', {}))} | user_tasks={len(data.get('user_tasks', {}))}")

        # Ensure directory exists
        os.makedirs(os.path.dirname(FILE_PATH), exist_ok=True)

        with open(FILE_PATH, "w") as f:
            json.dump(data, f, indent=4)

        logger.info("FILE STORAGE: Data saved successfully")

    except Exception as e:
        logger.error(f"FILE STORAGE: Failed to save data | error={str(e)}")
        raise


def get_or_create_task(title: str, description: str = None) -> Dict:
    """Get existing task or create a new one."""
    data = load_data()
    
    # Check if task exists by title
    for task_id, task in data.get("tasks", {}).items():
        if task["title"] == title:
            logger.info(f"FILE STORAGE: Task already exists | title={title} | id={task_id}")
            return task
    
    # Create new task
    if not data.get("tasks"):
        data["tasks"] = {}
    
    # Generate task ID
    task_id = max([int(tid) for tid in data["tasks"].keys()], default=0) + 1
    
    new_task = {
        "id": task_id,
        "title": title,
        "description": description,
    }
    
    data["tasks"][str(task_id)] = new_task
    save_data(data)
    
    logger.info(f"FILE STORAGE: New task created | title={title} | id={task_id}")
    return new_task


def add_task_for_user(user_id: int, title: str, description: str = None) -> Dict:
    """Add a task to a user."""
    data = load_data()
    
    # Get or create task
    task = get_or_create_task(title, description)
    task_id = task["id"]
    
    # Check if user already has this task
    if not data.get("user_tasks"):
        data["user_tasks"] = {}
    
    for ut_id, ut in data["user_tasks"].items():
        if ut["user_id"] == user_id and ut["task_id"] == task_id:
            logger.info(f"FILE STORAGE: User already has task | user_id={user_id} | task_id={task_id}")
            return ut
    
    # Create user-task relationship
    ut_id = max([int(utid) for utid in data["user_tasks"].keys()], default=0) + 1
    
    user_task = {
        "id": ut_id,
        "user_id": user_id,
        "task_id": task_id,
        "completed": False,
    }
    
    data["user_tasks"][str(ut_id)] = user_task
    save_data(data)
    
    logger.info(f"FILE STORAGE: UserTask created | user_id={user_id} | task_id={task_id}")
    return user_task


def add_multiple_tasks_for_user(user_id: int, tasks: List[Dict[str, Optional[str]]]) -> List[Dict]:
    """Add multiple tasks for a user."""
    user_tasks = []
    
    for task_data in tasks:
        title = task_data["title"]
        description = task_data.get("description")
        
        user_task = add_task_for_user(user_id, title, description)
        user_tasks.append(user_task)
    
    logger.info(f"FILE STORAGE: Bulk user-tasks created | user_id={user_id} | count={len(user_tasks)}")
    return user_tasks


def get_user_tasks(user_id: int) -> List[Dict]:
    """Get all tasks for a specific user."""
    data = load_data()
    
    user_tasks = []
    tasks_map = {str(t["id"]): t for t in data.get("tasks", {}).values()}
    
    for ut in data.get("user_tasks", {}).values():
        if ut["user_id"] == user_id:
            task = tasks_map.get(str(ut["task_id"]))
            user_tasks.append({
                **ut,
                "task": task
            })
    
    logger.info(f"FILE STORAGE: Loaded user tasks | user_id={user_id} | count={len(user_tasks)}")
    return user_tasks


def complete_user_task(user_id: int, task_id: int) -> Optional[Dict]:
    """Mark a task as completed for a user."""
    data = load_data()
    
    for ut in data.get("user_tasks", {}).values():
        if ut["user_id"] == user_id and ut["task_id"] == task_id:
            ut["completed"] = True
            save_data(data)
            logger.info(f"FILE STORAGE: UserTask completed | user_id={user_id} | task_id={task_id}")
            return ut
    
    logger.warning(f"FILE STORAGE: UserTask not found | user_id={user_id} | task_id={task_id}")
    return None