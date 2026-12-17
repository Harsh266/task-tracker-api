"""FastAPI Task Tracker API."""

from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Task Tracker API")

TASKS: list[dict] = [
    {"id": 1, "title": "Set up project structure", "status": "done", "priority": "high"},
    {"id": 2, "title": "Implement task filtering", "status": "in_progress", "priority": "high"},
    {"id": 3, "title": "Write API documentation", "status": "todo", "priority": "medium"},
]


class TaskCreate(BaseModel):
    title: str
    status: str = "todo"
    priority: str = "medium"


def filter_tasks(
    tasks: list[dict],
    status: Optional[str] = None,
    priority: Optional[str] = None,
) -> list[dict]:
    """Filter tasks by optional status and/or priority."""
    results = tasks
    if status is not None:
        results = [task for task in results if task.get("status") == status]
    if priority is not None:
        results = [task for task in results if task.get("priority") == priority]
    return results


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "Task Tracker API"}


@app.get("/tasks")
def get_tasks(
    status: Optional[str] = None,
    priority: Optional[str] = None,
) -> list[dict]:
    return filter_tasks(TASKS, status=status, priority=priority)


@app.get("/tasks/{task_id}")
def get_task(task_id: int) -> dict:
    for task in TASKS:
        if task["id"] == task_id:
            return task
    raise HTTPException(status_code=404, detail="Task not found")


@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate) -> dict:
    next_id = max((t["id"] for t in TASKS), default=0) + 1
    new_task = {
        "id": next_id,
        "title": task.title,
        "status": task.status,
        "priority": task.priority,
    }
    TASKS.append(new_task)
    return new_task
