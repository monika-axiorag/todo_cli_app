import json
import os

FILE_PATH = "data/tasks.json"


def load_tasks():
    """
    Load tasks from JSON file.

    Returns:
        list: List of task dictionaries.
    """
    # If file doesn't exist → return empty list
    if not os.path.exists(FILE_PATH):
        return []

    try:
        with open(FILE_PATH, "r") as f:
            content = f.read().strip()

            # Handle empty file
            if not content:
                return []

            return json.loads(content)

    except json.JSONDecodeError:
        # Handle corrupted JSON
        return []


def save_tasks(tasks):
    """
    Save tasks to JSON file.

    Args:
        tasks (list): List of task dictionaries.
    """
    # Ensure directory exists
    os.makedirs(os.path.dirname(FILE_PATH), exist_ok=True)

    with open(FILE_PATH, "w") as f:
        json.dump(tasks, f, indent=4)