import json
import os
import uuid
from todo_app.config import TASKS_FILE


def load_tasks():
    if not os.path.exists(TASKS_FILE):
        return []

    with open(TASKS_FILE, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_tasks(tasks):
    try:
        with open(TASKS_FILE, "w") as f:
            json.dump(tasks, f, indent=4)

    except Exception as e:
        raise RuntimeError(f"Error saving tasks: {e}")


def add_task(title):
    tasks = load_tasks()
    tasks.append({
        "id": str(uuid.uuid4()),  # 👈 important
        "title": title,
        "completed": False
    })
    save_tasks(tasks)
    

def list_tasks():
    tasks = load_tasks()
    for i, task in enumerate(tasks, 1):
        status = "✔" if task["completed"] else "✘"
        print(f"{i}. [{status}] {task['title']}")


def complete_task(index):
    tasks = load_tasks()
    if 0 <= index < len(tasks):
        tasks[index]["completed"] = True
        save_tasks(tasks)


def delete_task(index):
    tasks = load_tasks()
    if 0 <= index < len(tasks):
        tasks.pop(index)
        save_tasks(tasks)