import json
import os
from typing import List, Dict

from app.utils.logger import logger

FILE_PATH = "data/tasks.json"


def load_tasks() -> List[Dict]:
    """
    Load tasks from JSON file.

    Returns:
        List[Dict]: List of task dictionaries.

    Behavior:
        - Returns empty list if file does not exist
        - Returns empty list if file is empty
        - Returns empty list if JSON is corrupted
    """
    try:
        if not os.path.exists(FILE_PATH):
            logger.info("STORAGE: Task file not found, returning empty list")
            return []

        with open(FILE_PATH, "r") as f:
            content = f.read().strip()

            if not content:
                logger.warning("STORAGE: Task file is empty")
                return []

            data = json.loads(content)

            logger.info(f"STORAGE: Loaded tasks | count={len(data)}")
            return data

    except json.JSONDecodeError:
        logger.error("STORAGE: Corrupted JSON file, returning empty list")
        return []

    except Exception as e:
        logger.error(f"STORAGE: Failed to load tasks | error={str(e)}")
        raise


def save_tasks(tasks: List[Dict]) -> None:
    """
    Save tasks to JSON file.

    Args:
        tasks (List[Dict]): List of task dictionaries.

    Raises:
        Exception: If writing to file fails.
    """
    try:
        logger.info(f"STORAGE: Saving tasks | count={len(tasks)}")

        # Ensure directory exists
        os.makedirs(os.path.dirname(FILE_PATH), exist_ok=True)

        with open(FILE_PATH, "w") as f:
            json.dump(tasks, f, indent=4)

        logger.info("STORAGE: Tasks saved successfully")

    except Exception as e:
        logger.error(f"STORAGE: Failed to save tasks | error={str(e)}")
        raise