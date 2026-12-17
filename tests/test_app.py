import pytest
from fastapi.testclient import TestClient

from app import app, tasks

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_tasks():
    tasks.clear()
    yield
    tasks.clear()


def test_root_and_health():
    root = client.get("/")
    assert root.status_code == 200
    assert root.json()["message"] == "Task Tracker API is running"
    assert client.get("/health").json() == {"status": "ok"}


def test_create_task():
    payload = {
        "task_id": 1,
        "title": "Set up CI",
        "description": "Configure GitHub Actions workflow",
        "status": "pending",
    }
    response = client.post("/tasks", json=payload)
    assert response.status_code == 201
    assert response.json() == payload


def test_create_duplicate_task_returns_400():
    payload = {
        "task_id": 1,
        "title": "First task",
        "description": "Initial task",
        "status": "pending",
    }
    client.post("/tasks", json=payload)
    response = client.post("/tasks", json=payload)
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]


def test_list_and_filter_tasks():
    client.post(
        "/tasks",
        json={"task_id": 1, "title": "Task 1", "description": "Desc 1", "status": "pending"},
    )
    client.post(
        "/tasks",
        json={"task_id": 2, "title": "Task 2", "description": "Desc 2", "status": "in_progress"},
    )

    all_response = client.get("/tasks")
    assert all_response.status_code == 200
    assert len(all_response.json()) == 2

    filtered = client.get("/tasks", params={"status": "in_progress"})
    assert filtered.status_code == 200
    data = filtered.json()
    assert len(data) == 1
    assert data[0]["task_id"] == 2


def test_get_task_by_id_and_not_found():
    payload = {
        "task_id": 10,
        "title": "Read docs",
        "description": "Review FastAPI docs",
        "status": "completed",
    }
    client.post("/tasks", json=payload)

    found = client.get("/tasks/10")
    assert found.status_code == 200
    assert found.json() == payload

    missing = client.get("/tasks/999")
    assert missing.status_code == 404
    assert missing.json() == {"detail": "Task with task_id 999 not found"}


def test_update_task_status():
    client.post(
        "/tasks",
        json={"task_id": 5, "title": "Deploy", "description": "Push to GitHub", "status": "pending"},
    )
    response = client.patch("/tasks/5/status", json={"status": "completed"})
    assert response.status_code == 200
    assert response.json()["status"] == "completed"
