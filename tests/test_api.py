"""
Integration tests for FastAPI endpoints.
"""

from uuid import uuid4

from fastapi.testclient import TestClient


class TestTaskAPI:
    """Test cases for Task API endpoints."""

    def test_root_endpoint(self, client: TestClient):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data

    def test_health_check(self, client: TestClient):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    def test_create_task_success(self, client: TestClient, sample_task_data):
        """Test successful task creation."""
        response = client.post("/api/v1/tasks", json=sample_task_data)
        assert response.status_code == 201

        data = response.json()
        assert data["name"] == sample_task_data["name"]
        assert data["description"] == sample_task_data["description"]
        assert data["status"] == sample_task_data["status"]
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    def test_create_task_invalid_data(self, client: TestClient):
        """Test task creation with invalid data."""
        invalid_data = {"name": "", "description": "Invalid task"}
        response = client.post("/api/v1/tasks", json=invalid_data)
        assert response.status_code == 422

    def test_get_task_success(self, client: TestClient, sample_task_data):
        """Test successful task retrieval."""
        # Create a task first
        create_response = client.post("/api/v1/tasks", json=sample_task_data)
        task_id = create_response.json()["id"]

        # Retrieve the task
        response = client.get(f"/api/v1/tasks/{task_id}")
        assert response.status_code == 200

        data = response.json()
        assert data["id"] == task_id
        assert data["name"] == sample_task_data["name"]

    def test_get_task_not_found(self, client: TestClient):
        """Test task retrieval with non-existent ID."""
        fake_id = str(uuid4())
        response = client.get(f"/api/v1/tasks/{fake_id}")
        assert response.status_code == 404

    def test_get_task_invalid_uuid(self, client: TestClient):
        """Test task retrieval with invalid UUID."""
        response = client.get("/api/v1/tasks/invalid-uuid")
        assert response.status_code == 422

    def test_get_tasks_empty_list(self, client: TestClient):
        """Test getting tasks when no tasks exist."""
        response = client.get("/api/v1/tasks")
        assert response.status_code == 200

        data = response.json()
        assert data["items"] == []
        assert data["total"] == 0
        assert data["page"] == 1
        assert data["page_size"] == 10

    def test_get_tasks_with_pagination(self, client: TestClient, multiple_task_data):
        """Test task list with pagination."""
        # Create multiple tasks
        task_ids = []
        for task_data in multiple_task_data:
            response = client.post("/api/v1/tasks", json=task_data)
            task_ids.append(response.json()["id"])

        # Test first page
        response = client.get("/api/v1/tasks?page=1&page_size=2")
        assert response.status_code == 200

        data = response.json()
        assert len(data["items"]) == 2
        assert data["total"] == 4
        assert data["page"] == 1
        assert data["page_size"] == 2
        assert data["total_pages"] == 2

    def test_get_tasks_with_status_filter(self, client: TestClient, multiple_task_data):
        """Test task list with status filtering."""
        # Create multiple tasks
        for task_data in multiple_task_data:
            client.post("/api/v1/tasks", json=task_data)

        # Filter by created status
        response = client.get("/api/v1/tasks?status=created")
        assert response.status_code == 200

        data = response.json()
        assert data["total"] == 2  # Two tasks with "created" status
        for item in data["items"]:
            assert item["status"] == "created"

    def test_get_tasks_with_search(self, client: TestClient):
        """Test task list with search functionality."""
        # Create tasks with specific names
        tasks = [
            {"name": "Important Meeting", "description": "Regular description"},
            {"name": "Regular Task", "description": "Important details"},
            {"name": "Other Task", "description": "Nothing special"},
        ]

        for task_data in tasks:
            client.post("/api/v1/tasks", json=task_data)

        # Search for "Important"
        response = client.get("/api/v1/tasks?search=Important")
        assert response.status_code == 200

        data = response.json()
        assert data["total"] == 2  # Two tasks contain "Important"

    def test_update_task_success(self, client: TestClient, sample_task_data):
        """Test successful task update."""
        # Create a task first
        create_response = client.post("/api/v1/tasks", json=sample_task_data)
        task_id = create_response.json()["id"]

        # Update the task
        update_data = {"name": "Updated Task Name", "status": "in_progress"}
        response = client.put(f"/api/v1/tasks/{task_id}", json=update_data)
        assert response.status_code == 200

        data = response.json()
        assert data["name"] == "Updated Task Name"
        assert data["status"] == "in_progress"
        assert data["description"] == sample_task_data["description"]  # Unchanged

    def test_update_task_not_found(self, client: TestClient):
        """Test updating a non-existent task."""
        fake_id = str(uuid4())
        update_data = {"name": "Updated Name"}

        response = client.put(f"/api/v1/tasks/{fake_id}", json=update_data)
        assert response.status_code == 404

    def test_update_task_invalid_data(self, client: TestClient, sample_task_data):
        """Test updating task with invalid data."""
        # Create a task first
        create_response = client.post("/api/v1/tasks", json=sample_task_data)
        task_id = create_response.json()["id"]

        # Try to update with invalid data
        invalid_update = {"name": ""}  # Empty name should be invalid
        response = client.put(f"/api/v1/tasks/{task_id}", json=invalid_update)
        assert response.status_code == 422

    def test_delete_task_success(self, client: TestClient, sample_task_data):
        """Test successful task deletion."""
        # Create a task first
        create_response = client.post("/api/v1/tasks", json=sample_task_data)
        task_id = create_response.json()["id"]

        # Delete the task
        response = client.delete(f"/api/v1/tasks/{task_id}")
        assert response.status_code == 204

        # Verify task is deleted
        get_response = client.get(f"/api/v1/tasks/{task_id}")
        assert get_response.status_code == 404

    def test_delete_task_not_found(self, client: TestClient):
        """Test deleting a non-existent task."""
        fake_id = str(uuid4())
        response = client.delete(f"/api/v1/tasks/{fake_id}")
        assert response.status_code == 404

    def test_get_task_statistics(self, client: TestClient, multiple_task_data):
        """Test task statistics endpoint."""
        # Create multiple tasks with different statuses
        for task_data in multiple_task_data:
            client.post("/api/v1/tasks", json=task_data)

        response = client.get("/api/v1/tasks/statistics/summary")
        assert response.status_code == 200

        data = response.json()
        assert "total" in data
        assert "created" in data
        assert "in_progress" in data
        assert "completed" in data
        assert data["total"] == 4
        assert data["created"] == 2
        assert data["in_progress"] == 1
        assert data["completed"] == 1
