import uuid
from app.storage.file_store import load_tasks, save_tasks


def add_task(title: str):
    """
    Add a single task.
    """
    tasks = load_tasks()

    new_task = {
        "id": str(uuid.uuid4()),
        "title": title,
        "completed": False
    }

    tasks.append(new_task)
    save_tasks(tasks)

    return new_task


def add_multiple_tasks(titles):
    """
    Add multiple tasks.
    """
    return [add_task(title) for title in titles]


def get_all_tasks():
    """
    Retrieve all tasks.
    """
    return load_tasks()


def complete_task(task_id: str):
    """
    Mark a task as completed.
    """
    tasks = load_tasks()

    for task in tasks:
        if task["id"] == task_id:
            task["completed"] = True
            save_tasks(tasks)
            return task

    return None