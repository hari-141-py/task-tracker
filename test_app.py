import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_health_returns_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_list_is_empty_at_start(client):
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.get_json() == []


def test_create_task(client):
    response = client.post("/tasks", json={"title": "Write Jenkinsfile"})
    assert response.status_code == 201
    assert response.get_json() == {
        "id": 1,
        "title": "Write Jenkinsfile",
        "done": False,
    }


def test_create_task_rejects_missing_title(client):
    response = client.post("/tasks", json={})
    assert response.status_code == 400
    assert response.get_json() == {"error": "title is required"}


def test_create_task_rejects_blank_title(client):
    response = client.post("/tasks", json={"title": "   "})
    assert response.status_code == 400


def test_get_task_and_missing_task(client):
    client.post("/tasks", json={"title": "Scan with SonarQube"})
    found = client.get("/tasks/1")
    assert found.status_code == 200
    assert found.get_json()["title"] == "Scan with SonarQube"

    missing = client.get("/tasks/99")
    assert missing.status_code == 404


def test_complete_task(client):
    client.post("/tasks", json={"title": "Build Docker image"})
    response = client.post("/tasks/1/complete")
    assert response.status_code == 200
    assert response.get_json()["done"] is True


def test_complete_missing_task_returns_404(client):
    response = client.post("/tasks/42/complete")
    assert response.status_code == 404
