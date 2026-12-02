import pytest
from fastapi.testclient import TestClient

from main import DB, app


client = TestClient(app)


def setup_function():
    DB.clear()


def test_create_task_with_defaults():
    response = client.post("/tasks", json={"title": "Nueva tarea"})

    assert response.status_code == 201
    task = response.json()
    assert task["title"] == "Nueva tarea"
    assert task["description"] is None
    assert task["status"] == "todo"
    assert task["assignee"] is None
    assert task["id"]
    assert task["created_at"]


@pytest.mark.parametrize(
    "payload",
    [
        {"title": ""},
        {"title": "a" * 201},
        {"title": "Tarea", "status": "invalid"},
        {"title": "Tarea", "assignee": "not-an-email"},
    ],
)
def test_create_task_invalid_payload(payload):
    response = client.post("/tasks", json=payload)

    assert response.status_code == 422


@pytest.mark.parametrize("method", ["get", "patch", "delete"])
def test_task_not_found(method):
    kwargs = {"json": {"title": "Actualizada"}} if method == "patch" else {}
    response = client.request(method, "/tasks/nonexistent", **kwargs)

    assert response.status_code == 404


def test_filter_tasks_by_status():
    todo = client.post("/tasks", json={"title": "Pendiente"}).json()
    done = client.post("/tasks", json={"title": "Terminada", "status": "done"}).json()

    response = client.get("/tasks", params={"status": "done"})

    assert response.status_code == 200
    assert response.json() == [done]
    assert todo["id"] != done["id"]


def test_patch_task_preserves_unsent_fields():
    created = client.post(
        "/tasks",
        json={
            "title": "Original",
            "description": "Descripción",
            "status": "in_progress",
            "assignee": "user@example.com",
        },
    ).json()

    response = client.patch(f"/tasks/{created['id']}", json={"title": "Actualizada"})

    assert response.status_code == 200
    assert response.json() == {**created, "title": "Actualizada"}
    assert client.get(f"/tasks/{created['id']}").json() == response.json()


def test_delete_task():
    task = client.post("/tasks", json={"title": "Tarea"}).json()

    response = client.delete(f"/tasks/{task['id']}")

    assert response.status_code == 204
    assert client.get(f"/tasks/{task['id']}").status_code == 404