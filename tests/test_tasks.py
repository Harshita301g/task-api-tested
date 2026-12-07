from datetime import datetime, timedelta, timezone


def future_date(days=1):
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


def past_date(days=1):
    return (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()


def create_task(client, **overrides):
    payload = {"title": "Write tests", "description": "cover the API"}
    payload.update(overrides)
    return client.post("/tasks", json=payload)


def test_create_task_success(client):
    response = create_task(client, priority="high", due_date=future_date())
    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Write tests"
    assert body["priority"] == "high"
    assert body["status"] == "todo"
    assert body["completed"] is False
    assert "id" in body


def test_create_task_blank_title_rejected(client):
    response = create_task(client, title="   ")
    assert response.status_code == 422


def test_create_task_past_due_date_rejected(client):
    response = create_task(client, due_date=past_date())
    assert response.status_code == 422


def test_create_task_defaults(client):
    response = create_task(client)
    body = response.json()
    assert body["priority"] == "medium"
    assert body["due_date"] is None


def test_list_tasks_empty(client):
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == []


def test_list_tasks_returns_created(client):
    create_task(client, title="Task A")
    create_task(client, title="Task B", priority="low")
    response = client.get("/tasks")
    assert response.status_code == 200
    titles = [t["title"] for t in response.json()]
    assert titles == ["Task A", "Task B"]


def test_list_tasks_filter_by_priority(client):
    create_task(client, title="Low one", priority="low")
    create_task(client, title="High one", priority="high")
    response = client.get("/tasks", params={"priority": "high"})
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["title"] == "High one"


def test_list_tasks_filter_by_status(client):
    create_task(client, title="Todo task")
    created = create_task(client, title="Doing task", status="in_progress")
    assert created.status_code == 201
    response = client.get("/tasks", params={"status": "in_progress"})
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["title"] == "Doing task"


def test_get_task_success(client):
    created = create_task(client).json()
    response = client.get(f"/tasks/{created['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_get_task_not_found(client):
    response = client.get("/tasks/999")
    assert response.status_code == 404


def test_update_task_success(client):
    created = create_task(client).json()
    response = client.patch(f"/tasks/{created['id']}", json={"title": "Updated title"})
    assert response.status_code == 200
    assert response.json()["title"] == "Updated title"


def test_update_task_partial_leaves_other_fields(client):
    created = create_task(client, priority="high").json()
    response = client.patch(f"/tasks/{created['id']}", json={"description": "new description"})
    body = response.json()
    assert body["description"] == "new description"
    assert body["priority"] == "high"


def test_update_task_not_found(client):
    response = client.patch("/tasks/999", json={"title": "x"})
    assert response.status_code == 404


def test_update_task_blank_title_rejected(client):
    created = create_task(client).json()
    response = client.patch(f"/tasks/{created['id']}", json={"title": "  "})
    assert response.status_code == 422


def test_update_task_past_due_date_rejected(client):
    created = create_task(client).json()
    response = client.patch(f"/tasks/{created['id']}", json={"due_date": past_date()})
    assert response.status_code == 422


def test_delete_task_success(client):
    created = create_task(client).json()
    response = client.delete(f"/tasks/{created['id']}")
    assert response.status_code == 204
    assert client.get(f"/tasks/{created['id']}").status_code == 404


def test_delete_task_not_found(client):
    response = client.delete("/tasks/999")
    assert response.status_code == 404


def test_complete_task_success(client):
    created = create_task(client).json()
    response = client.post(f"/tasks/{created['id']}/complete")
    assert response.status_code == 200
    body = response.json()
    assert body["completed"] is True
    assert body["status"] == "done"


def test_complete_task_not_found(client):
    response = client.post("/tasks/999/complete")
    assert response.status_code == 404


def test_complete_archived_task_rejected(client):
    created = create_task(client, status="archived").json()
    response = client.post(f"/tasks/{created['id']}/complete")
    assert response.status_code == 409
