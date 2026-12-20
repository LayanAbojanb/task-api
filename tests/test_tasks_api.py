"""API tests based on docs/API_SPEC.md."""


def create_task(client, title="Write CI"):
    response = client.post("/tasks", json={"title": title})
    assert response.status_code == 201
    return response.json()


# 1. Success: POST /tasks creates a task that starts as "todo"
def test_create_task_starts_as_todo(client):
    response = client.post("/tasks", json={"title": "Write CI"})
    assert response.status_code == 201
    body = response.json()
    assert isinstance(body["id"], int)
    assert body["title"] == "Write CI"
    assert body["status"] == "todo"


# 2. Bad input: empty title or title longer than 120 chars -> 422
def test_create_task_rejects_empty_title(client):
    response = client.post("/tasks", json={"title": ""})
    assert response.status_code == 422


def test_create_task_rejects_title_over_120_chars(client):
    response = client.post("/tasks", json={"title": "a" * 121})
    assert response.status_code == 422
    assert client.get("/tasks").json() == []


# 3. Status update: PATCH changes the status and the change is saved
def test_update_task_status_to_done(client):
    task = create_task(client)
    response = client.patch(f"/tasks/{task['id']}", json={"status": "done"})
    assert response.status_code == 200
    assert response.json()["status"] == "done"
    assert client.get("/tasks").json()[0]["status"] == "done"


def test_update_task_rejects_invalid_status(client):
    task = create_task(client)
    response = client.patch(f"/tasks/{task['id']}", json={"status": "finished"})
    assert response.status_code == 422


# 4. Error case: unknown id -> 404
def test_update_unknown_task_returns_404(client):
    response = client.patch("/tasks/999", json={"status": "done"})
    assert response.status_code == 404


def test_delete_unknown_task_returns_404(client):
    response = client.delete("/tasks/999")
    assert response.status_code == 404


def test_delete_task_returns_204_and_removes_it(client):
    task = create_task(client)
    response = client.delete(f"/tasks/{task['id']}")
    assert response.status_code == 204
    assert client.get("/tasks").json() == []


# Boundary: exactly 120 chars is the maximum allowed (review feedback)
def test_create_task_accepts_title_of_exactly_120_chars(client):
    response = client.post("/tasks", json={"title": "a" * 120})
    assert response.status_code == 201
    assert len(response.json()["title"]) == 120
