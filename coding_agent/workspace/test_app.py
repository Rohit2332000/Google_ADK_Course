import pytest
from fastapi.testclient import TestClient
from app import app, reset_db

client = TestClient(app)

@pytest.fixture(autouse=True)
def reset_state():
    reset_db()
    yield
    reset_db()

def test_create_todo():
    response = client.post("/todos", json={"title": "Buy milk", "description": "2% milk"})
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Buy milk"
    assert data["description"] == "2% milk"
    assert data["completed"] is False

def test_list_todos():
    response = client.get("/todos")
    assert response.status_code == 200
    assert response.json() == []

    client.post("/todos", json={"title": "Task 1"})
    client.post("/todos", json={"title": "Task 2"})
    
    response = client.get("/todos")
    assert response.status_code == 200
    todos = response.json()
    assert len(todos) == 2
    assert todos[0]["title"] == "Task 1"
    assert todos[1]["title"] == "Task 2"

def test_get_todo():
    res_create = client.post("/todos", json={"title": "Read book"})
    todo_id = res_create.json()["id"]

    response = client.get(f"/todos/{todo_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Read book"

def test_get_todo_not_found():
    response = client.get("/todos/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Todo not found"}

def test_update_todo():
    res_create = client.post("/todos", json={"title": "Old title", "completed": False})
    todo_id = res_create.json()["id"]

    response = client.put(f"/todos/{todo_id}", json={"title": "New title", "completed": True})
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "New title"
    assert data["completed"] is True

def test_update_todo_not_found():
    response = client.put("/todos/999", json={"title": "Non-existent"})
    assert response.status_code == 404

def test_delete_todo():
    res_create = client.post("/todos", json={"title": "Delete me"})
    todo_id = res_create.json()["id"]

    response = client.delete(f"/todos/{todo_id}")
    assert response.status_code == 200
    assert response.json()["id"] == todo_id

    response_get = client.get(f"/todos/{todo_id}")
    assert response_get.status_code == 404

def test_delete_todo_not_found():
    response = client.delete("/todos/999")
    assert response.status_code == 404
