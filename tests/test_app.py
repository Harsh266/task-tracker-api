from fastapi.testclient import TestClient

from app import TASKS, app

client = TestClient(app)


def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Task Tracker API"}


def test_get_all_tasks():
    response = client.get("/tasks")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 3


def test_filter_tasks_by_status_and_priority():
    response = client.get("/tasks", params={"status": "in_progress", "priority": "high"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Implement task filtering"


def test_get_task_not_found():
    response = client.get("/tasks/9999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


def test_create_task():
    initial_count = len(TASKS)
    payload = {"title": "Configure CI pipeline", "status": "todo", "priority": "high"}
    response = client.post("/tasks", json=payload)
    assert response.status_code == 201
    created = response.json()
    assert created["title"] == "Configure CI pipeline"
    assert created["status"] == "todo"
    assert created["priority"] == "high"
    assert len(TASKS) == initial_count + 1
    TASKS.pop()
