"""Task Tracker API application entry point."""

from typing import Optional

TASKS = [
    {"id": 1, "title": "Set up project structure", "status": "done", "priority": "high"},
    {"id": 2, "title": "Implement task filtering", "status": "in_progress", "priority": "high"},
    {"id": 3, "title": "Write API documentation", "status": "todo", "priority": "medium"},
]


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


def main() -> None:
    print("Task Tracker API")
    pending_high = filter_tasks(TASKS, status="in_progress", priority="high")
    print("Filtered tasks:", pending_high)


if __name__ == "__main__":
    main()
