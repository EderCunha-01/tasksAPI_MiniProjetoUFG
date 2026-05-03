"""
Test suite for Task API routes with isolated dependencies.

This module provides comprehensive tests for CRUD endpoints:
- POST /api/tasks (201 Created)
- GET /api/tasks (200 OK)
- GET /api/tasks/{task_id} (200 OK or 404 Not Found)
- PUT /api/tasks/{task_id} (200 OK or 404 Not Found)
- DELETE /api/tasks/{task_id} (204 No Content or 404 Not Found)

Dependency isolation ensures clean repository state between tests.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models.task import TaskCreate, TaskUpdate, TaskStatus, TaskPriority
from app.repositories.task_repository import TaskRepository
from app.services.task_service import TaskService
from app.api.task_routes import get_task_service


@pytest.fixture
def clean_repository():
    """Provide a clean TaskRepository instance for each test."""
    repo = TaskRepository()
    yield repo
    # Cleanup is automatic as repo is garbage collected


@pytest.fixture
def task_service(clean_repository):
    """Provide a TaskService with isolated repository."""
    return TaskService(clean_repository)


@pytest.fixture
def client(task_service):
    """
    Provide TestClient with overridden dependency.
    
    This ensures each test gets a fresh, isolated service instance
    with no shared state between tests.
    """
    def override_get_task_service():
        return task_service
    
    # Override the dependency
    app.dependency_overrides[get_task_service] = override_get_task_service
    
    # Create client
    client = TestClient(app)
    
    yield client
    
    # Cleanup: restore original dependency
    app.dependency_overrides.clear()


# ============================================================================
# POST /api/tasks - Create Task (201 Created)
# ============================================================================

class TestCreateTask:
    """Tests for creating tasks with POST /api/tasks."""

    def test_create_task_returns_201(self, client):
        """Test creating a task returns 201 Created status."""
        payload = {
            "title": "Complete project",
            "description": "Finish the FastAPI backend",
            "status": "TODO",
            "priority": "HIGH",
        }
        
        response = client.post("/api/tasks", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        assert data["id"] == 1
        assert data["title"] == "Complete project"
        assert data["status"] == "TODO"
        assert data["priority"] == "HIGH"
        assert "created_at" in data
        assert "updated_at" in data

    def test_create_task_with_minimal_fields(self, client):
        """Test creating a task with only required field (title)."""
        payload = {"title": "Minimal task"}
        
        response = client.post("/api/tasks", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Minimal task"
        assert data["status"] == "TODO"  # Default status
        assert data["priority"] == "MEDIUM"  # Default priority

    def test_create_multiple_tasks_increments_id(self, client):
        """Test that IDs are incremented for multiple tasks."""
        task1 = {"title": "Task 1"}
        task2 = {"title": "Task 2"}
        
        resp1 = client.post("/api/tasks", json=task1)
        resp2 = client.post("/api/tasks", json=task2)
        
        assert resp1.status_code == 201
        assert resp2.status_code == 201
        assert resp1.json()["id"] == 1
        assert resp2.json()["id"] == 2

    def test_create_task_missing_title_returns_422(self, client):
        """Test that creating task without title returns 422 Unprocessable Entity."""
        payload = {"description": "No title provided"}
        
        response = client.post("/api/tasks", json=payload)
        
        assert response.status_code == 422


# ============================================================================
# GET /api/tasks - List Tasks (200 OK)
# ============================================================================

class TestListTasks:
    """Tests for listing tasks with GET /api/tasks."""

    def test_list_empty_tasks_returns_200(self, client):
        """Test listing tasks from empty repository returns 200 OK."""
        response = client.get("/api/tasks")
        
        assert response.status_code == 200
        data = response.json()
        assert data["items"] == []
        assert data["total"] == 0
        assert data["limit"] == 10
        assert data["offset"] == 0

    def test_list_tasks_returns_created_tasks(self, client):
        """Test listing returns previously created tasks."""
        # Create some tasks
        client.post("/api/tasks", json={"title": "Task 1"})
        client.post("/api/tasks", json={"title": "Task 2"})
        
        response = client.get("/api/tasks")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        assert len(data["items"]) == 2
        assert data["items"][0]["title"] == "Task 1"
        assert data["items"][1]["title"] == "Task 2"

    def test_list_tasks_with_pagination(self, client):
        """Test pagination parameters (limit and offset)."""
        # Create 5 tasks
        for i in range(1, 6):
            client.post("/api/tasks", json={"title": f"Task {i}"})
        
        # Get first 2 tasks
        response = client.get("/api/tasks?limit=2&offset=0")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 2
        assert data["items"][0]["title"] == "Task 1"
        assert data["items"][1]["title"] == "Task 2"
        
        # Get next 2 tasks
        response = client.get("/api/tasks?limit=2&offset=2")
        data = response.json()
        assert len(data["items"]) == 2
        assert data["items"][0]["title"] == "Task 3"
        assert data["items"][1]["title"] == "Task 4"

    def test_list_tasks_filter_by_status(self, client):
        """Test filtering tasks by status."""
        client.post("/api/tasks", json={"title": "TODO task", "status": "TODO"})
        client.post("/api/tasks", json={"title": "Done task", "status": "DONE"})
        
        response = client.get("/api/tasks?status=DONE")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["title"] == "Done task"

    def test_list_tasks_filter_by_priority(self, client):
        """Test filtering tasks by priority."""
        client.post("/api/tasks", json={"title": "High priority", "priority": "HIGH"})
        client.post("/api/tasks", json={"title": "Low priority", "priority": "LOW"})
        
        response = client.get("/api/tasks?priority=HIGH")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["title"] == "High priority"


# ============================================================================
# GET /api/tasks/{task_id} - Get Single Task (200 OK or 404 Not Found)
# ============================================================================

class TestGetTask:
    """Tests for retrieving a single task with GET /api/tasks/{task_id}."""

    def test_get_existing_task_returns_200(self, client):
        """Test getting an existing task returns 200 OK."""
        # Create a task
        create_resp = client.post("/api/tasks", json={"title": "Test task"})
        task_id = create_resp.json()["id"]
        
        # Get the task
        response = client.get(f"/api/tasks/{task_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == task_id
        assert data["title"] == "Test task"

    def test_get_nonexistent_task_returns_404(self, client):
        """Test getting non-existent task returns 404 Not Found."""
        response = client.get("/api/tasks/999")
        
        assert response.status_code == 404
        data = response.json()
        assert "Task 999 not found" in data["detail"]

    def test_get_task_after_creation_has_timestamps(self, client):
        """Test that retrieved task includes created_at and updated_at."""
        create_resp = client.post("/api/tasks", json={"title": "Timestamped task"})
        task_id = create_resp.json()["id"]
        
        response = client.get(f"/api/tasks/{task_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert "created_at" in data
        assert "updated_at" in data
        assert data["created_at"] is not None
        assert data["updated_at"] is not None


# ============================================================================
# PUT /api/tasks/{task_id} - Update Task (200 OK or 404 Not Found)
# ============================================================================

class TestUpdateTask:
    """Tests for updating tasks with PUT /api/tasks/{task_id}."""

    def test_update_task_returns_200(self, client):
        """Test updating an existing task returns 200 OK."""
        # Create a task
        create_resp = client.post("/api/tasks", json={"title": "Original", "status": "TODO"})
        task_id = create_resp.json()["id"]
        
        # Update the task
        update_payload = {"status": "IN_PROGRESS", "priority": "HIGH"}
        response = client.put(f"/api/tasks/{task_id}", json=update_payload)
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "IN_PROGRESS"
        assert data["priority"] == "HIGH"
        assert data["title"] == "Original"  # Unchanged field

    def test_update_nonexistent_task_returns_404(self, client):
        """Test updating non-existent task returns 404 Not Found."""
        payload = {"status": "DONE"}
        
        response = client.put("/api/tasks/999", json=payload)
        
        assert response.status_code == 404

    def test_update_only_specific_fields(self, client):
        """Test partial update with only specific fields."""
        # Create task with defaults
        create_resp = client.post("/api/tasks", json={"title": "Task", "priority": "MEDIUM"})
        task_id = create_resp.json()["id"]
        
        # Update only priority
        response = client.put(f"/api/tasks/{task_id}", json={"priority": "CRITICAL"})
        
        assert response.status_code == 200
        data = response.json()
        assert data["priority"] == "CRITICAL"
        assert data["title"] == "Task"  # Unchanged

    def test_update_task_changes_updated_at(self, client):
        """Test that updated_at timestamp is updated on modification."""
        # Create task
        create_resp = client.post("/api/tasks", json={"title": "Task"})
        task_id = create_resp.json()["id"]
        created_at = create_resp.json()["updated_at"]
        
        # Update task
        response = client.put(f"/api/tasks/{task_id}", json={"status": "DONE"})
        
        assert response.status_code == 200
        data = response.json()
        assert data["updated_at"] >= created_at  # Should be same or later

    def test_update_task_with_empty_payload_keeps_fields(self, client):
        """Test that empty update payload doesn't break the task."""
        create_resp = client.post("/api/tasks", json={"title": "Task", "priority": "HIGH"})
        task_id = create_resp.json()["id"]
        
        response = client.put(f"/api/tasks/{task_id}", json={})
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Task"
        assert data["priority"] == "HIGH"


# ============================================================================
# DELETE /api/tasks/{task_id} - Delete Task (204 No Content or 404 Not Found)
# ============================================================================

class TestDeleteTask:
    """Tests for deleting tasks with DELETE /api/tasks/{task_id}."""

    def test_delete_existing_task_returns_204(self, client):
        """Test deleting an existing task returns 204 No Content."""
        # Create a task
        create_resp = client.post("/api/tasks", json={"title": "Task to delete"})
        task_id = create_resp.json()["id"]
        
        # Delete the task
        response = client.delete(f"/api/tasks/{task_id}")
        
        assert response.status_code == 204
        assert response.content == b""  # No content

    def test_delete_nonexistent_task_returns_404(self, client):
        """Test deleting non-existent task returns 404 Not Found."""
        response = client.delete("/api/tasks/999")
        
        assert response.status_code == 404

    def test_deleted_task_not_found_in_list(self, client):
        """Test that deleted task no longer appears in list."""
        # Create task
        create_resp = client.post("/api/tasks", json={"title": "Task"})
        task_id = create_resp.json()["id"]
        
        # Verify task exists
        response = client.get(f"/api/tasks/{task_id}")
        assert response.status_code == 200
        
        # Delete task
        response = client.delete(f"/api/tasks/{task_id}")
        assert response.status_code == 204
        
        # Verify task is gone
        response = client.get(f"/api/tasks/{task_id}")
        assert response.status_code == 404

    def test_get_deleted_task_returns_404(self, client):
        """Test getting a deleted task returns 404 Not Found."""
        # Create and delete task
        create_resp = client.post("/api/tasks", json={"title": "Temporary task"})
        task_id = create_resp.json()["id"]
        client.delete(f"/api/tasks/{task_id}")
        
        # Try to get deleted task
        response = client.get(f"/api/tasks/{task_id}")
        
        assert response.status_code == 404


# ============================================================================
# Integration Tests - Multiple Operations
# ============================================================================

class TestTaskIntegration:
    """Integration tests for complex scenarios."""

    def test_crud_workflow(self, client):
        """Test complete CRUD workflow: Create, Read, Update, Delete."""
        # Create
        create_resp = client.post("/api/tasks", json={"title": "CRUD task", "priority": "LOW"})
        assert create_resp.status_code == 201
        task_id = create_resp.json()["id"]
        
        # Read
        get_resp = client.get(f"/api/tasks/{task_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["title"] == "CRUD task"
        
        # Update
        update_resp = client.put(f"/api/tasks/{task_id}", json={"priority": "HIGH", "status": "DONE"})
        assert update_resp.status_code == 200
        assert update_resp.json()["priority"] == "HIGH"
        
        # Delete
        delete_resp = client.delete(f"/api/tasks/{task_id}")
        assert delete_resp.status_code == 204
        
        # Verify deleted
        final_get = client.get(f"/api/tasks/{task_id}")
        assert final_get.status_code == 404

    def test_isolation_between_tests(self, client):
        """
        Verify test isolation - each test gets a clean repository.
        
        This test manually verifies the isolation by checking
        that we can create tasks without interference from other tests.
        """
        # Should start with empty repository
        list_resp = client.get("/api/tasks")
        assert list_resp.json()["total"] == 0
        
        # Create a task
        create_resp = client.post("/api/tasks", json={"title": "Isolated task"})
        assert create_resp.status_code == 201
        
        # List should show only this task
        list_resp = client.get("/api/tasks")
        assert list_resp.json()["total"] == 1

    def test_status_codes_in_workflow(self, client):
        """Comprehensive test of all required status codes in realistic workflow."""
        # 201 Created - POST
        create_resp = client.post("/api/tasks", json={"title": "Status test"})
        assert create_resp.status_code == 201
        task_id = create_resp.json()["id"]
        
        # 200 OK - GET existing
        get_resp = client.get(f"/api/tasks/{task_id}")
        assert get_resp.status_code == 200
        
        # 200 OK - PUT existing
        update_resp = client.put(f"/api/tasks/{task_id}", json={"status": "DONE"})
        assert update_resp.status_code == 200
        
        # 200 OK - GET all
        list_resp = client.get("/api/tasks")
        assert list_resp.status_code == 200
        
        # 204 No Content - DELETE
        delete_resp = client.delete(f"/api/tasks/{task_id}")
        assert delete_resp.status_code == 204
        
        # 404 Not Found - GET deleted
        notfound_resp = client.get(f"/api/tasks/{task_id}")
        assert notfound_resp.status_code == 404
