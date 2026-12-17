import os
from typing import List, Literal, Optional
from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel
import uvicorn

APP_ENV = os.getenv("APP_ENV", "development")

app = FastAPI(title="Task Tracker API", description="In-memory Task Tracker built with FastAPI")

TaskStatus = Literal["pending", "in_progress", "completed"]


class Task(BaseModel):
    task_id: int
    title: str
    description: str
    status: TaskStatus


class TaskStatusUpdate(BaseModel):
    status: TaskStatus


# In-memory storage using a Python list
tasks: List[Task] = []


@app.get("/")
def root():
    return {"message": "Task Tracker API is running", "environment": APP_ENV, "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(task: Task):
    for existing_task in tasks:
        if existing_task.task_id == task.task_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Task with task_id {task.task_id} already exists",
            )
    tasks.append(task)
    return task


@app.get("/tasks", response_model=List[Task])
def list_tasks(status: Optional[TaskStatus] = Query(default=None, description="Filter tasks by status")):
    if status is not None:
        return [task for task in tasks if task.status == status]
    return tasks


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    for task in tasks:
        if task.task_id == task_id:
            return task
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Task with task_id {task_id} not found",
    )


@app.patch("/tasks/{task_id}/status", response_model=Task)
def update_task_status(task_id: int, status_update: TaskStatusUpdate):
    for task in tasks:
        if task.task_id == task_id:
            task.status = status_update.status
            return task
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Task with task_id {task_id} not found",
    )


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("app:app", host="0.0.0.0", port=port)
