import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.dependencies import get_task_service
from app.services.task_service import TaskService
from app.repositories.memory import InMemoryTaskRepository


@pytest.fixture
def client():
    repository = InMemoryTaskRepository()
    service = TaskService(repository)
    
    def override_get_task_service():
        return service
    
    app.dependency_overrides[get_task_service] = override_get_task_service
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


class TestCreateTask:
    def test_create_task_success(self, client):
        response = client.post("/tasks", json={
            "title": "Test Task",
            "description": "Test Description"
        })
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Test Task"
        assert data["description"] == "Test Description"
        assert data["completed"] is False
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data
    
    def test_create_task_minimal(self, client):
        response = client.post("/tasks", json={"title": "Minimal Task"})
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Minimal Task"
        assert data["description"] is None
    
    def test_create_task_empty_title(self, client):
        response = client.post("/tasks", json={"title": ""})
        
        assert response.status_code == 422
    
    def test_create_task_missing_title(self, client):
        response = client.post("/tasks", json={"description": "No title"})
        
        assert response.status_code == 422


class TestGetTasks:
    def test_get_tasks_empty(self, client):
        response = client.get("/tasks")
        
        assert response.status_code == 200
        assert response.json() == []
    
    def test_get_tasks_with_data(self, client):
        client.post("/tasks", json={"title": "Task 1"})
        client.post("/tasks", json={"title": "Task 2"})
        
        response = client.get("/tasks")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
    
    def test_get_tasks_filter_completed(self, client):
        client.post("/tasks", json={"title": "Not completed", "completed": False})
        client.post("/tasks", json={"title": "Completed", "completed": True})
        
        response = client.get("/tasks", params={"completed": True})
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == "Completed"


class TestGetTask:
    def test_get_task_success(self, client):
        create_response = client.post("/tasks", json={"title": "Find me"})
        task_id = create_response.json()["id"]
        
        response = client.get(f"/tasks/{task_id}")
        
        assert response.status_code == 200
        assert response.json()["title"] == "Find me"
    
    def test_get_task_not_found(self, client):
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.get(f"/tasks/{fake_id}")
        
        assert response.status_code == 404
        assert response.json()["detail"] == "Task not found"


class TestUpdateTask:
    def test_update_task_success(self, client):
        create_response = client.post("/tasks", json={"title": "Original"})
        task_id = create_response.json()["id"]
        
        response = client.put(f"/tasks/{task_id}", json={
            "title": "Updated",
            "completed": True
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated"
        assert data["completed"] is True
    
    def test_update_task_partial(self, client):
        create_response = client.post("/tasks", json={
            "title": "Original",
            "description": "Keep this"
        })
        task_id = create_response.json()["id"]
        
        response = client.put(f"/tasks/{task_id}", json={"completed": True})
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Original"
        assert data["description"] == "Keep this"
        assert data["completed"] is True
    
    def test_update_task_not_found(self, client):
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.put(f"/tasks/{fake_id}", json={"title": "Updated"})
        
        assert response.status_code == 404


class TestDeleteTask:
    def test_delete_task_success(self, client):
        create_response = client.post("/tasks", json={"title": "Delete me"})
        task_id = create_response.json()["id"]
        
        response = client.delete(f"/tasks/{task_id}")
        
        assert response.status_code == 204
        
        # Verify task is deleted
        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 404
    
    def test_delete_task_not_found(self, client):
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.delete(f"/tasks/{fake_id}")
        
        assert response.status_code == 404
