"""
Unit tests for CRUD operations.
"""

from uuid import uuid4

from sqlalchemy.orm import Session

from app.crud import task_crud
from app.models import TaskStatus
from app.schemas import TaskCreate, TaskUpdate


class TestTaskCRUD:
    """Test cases for TaskCRUD operations."""

    def test_create_task(self, db: Session):
        """Test creating a new task."""
        task_data = TaskCreate(
            name="Test Task", description="Test Description", status=TaskStatus.CREATED
        )

        task = task_crud.create_task(db, task_data)

        assert task.id is not None
        assert task.name == "Test Task"
        assert task.description == "Test Description"
        assert task.status == TaskStatus.CREATED
        assert task.created_at is not None
        assert task.updated_at is not None

    def test_get_task_existing(self, db: Session):
        """Test retrieving an existing task."""
        # Create a task first
        task_data = TaskCreate(name="Get Test", description="Test get operation")
        created_task = task_crud.create_task(db, task_data)

        # Retrieve the task
        retrieved_task = task_crud.get_task(db, created_task.id)

        assert retrieved_task is not None
        assert retrieved_task.id == created_task.id
        assert retrieved_task.name == "Get Test"

    def test_get_task_nonexistent(self, db: Session):
        """Test retrieving a non-existent task."""
        fake_id = uuid4()
        task = task_crud.get_task(db, fake_id)
        assert task is None

    def test_get_tasks_pagination(self, db: Session):
        """Test task pagination."""
        # Create multiple tasks
        for i in range(15):
            task_data = TaskCreate(name=f"Task {i}", description=f"Description {i}")
            task_crud.create_task(db, task_data)

        # Test first page
        tasks, total = task_crud.get_tasks(db, skip=0, limit=10)
        assert len(tasks) == 10
        assert total == 15

        # Test second page
        tasks, total = task_crud.get_tasks(db, skip=10, limit=10)
        assert len(tasks) == 5
        assert total == 15

    def test_get_tasks_filter_by_status(self, db: Session):
        """Test filtering tasks by status."""
        # Create tasks with different statuses
        task1_data = TaskCreate(name="Task 1", status=TaskStatus.CREATED)
        task2_data = TaskCreate(name="Task 2", status=TaskStatus.IN_PROGRESS)
        task3_data = TaskCreate(name="Task 3", status=TaskStatus.COMPLETED)

        task_crud.create_task(db, task1_data)
        task_crud.create_task(db, task2_data)
        task_crud.create_task(db, task3_data)

        # Filter by status
        tasks, total = task_crud.get_tasks(db, status=TaskStatus.CREATED)
        assert len(tasks) == 1
        assert total == 1
        assert tasks[0].status == TaskStatus.CREATED

    def test_get_tasks_search(self, db: Session):
        """Test searching tasks by name and description."""
        # Create tasks with searchable content
        task1_data = TaskCreate(
            name="Important Task", description="Regular description"
        )
        task2_data = TaskCreate(name="Regular Task", description="Important details")
        task3_data = TaskCreate(name="Other Task", description="Nothing special")

        task_crud.create_task(db, task1_data)
        task_crud.create_task(db, task2_data)
        task_crud.create_task(db, task3_data)

        # Search for "Important"
        tasks, total = task_crud.get_tasks(db, search="Important")
        assert len(tasks) == 2
        assert total == 2

    def test_update_task_existing(self, db: Session):
        """Test updating an existing task."""
        # Create a task
        task_data = TaskCreate(name="Original Name", description="Original Description")
        created_task = task_crud.create_task(db, task_data)

        # Update the task
        update_data = TaskUpdate(name="Updated Name", status=TaskStatus.IN_PROGRESS)
        updated_task = task_crud.update_task(db, created_task.id, update_data)

        assert updated_task is not None
        assert updated_task.name == "Updated Name"
        assert updated_task.description == "Original Description"  # Unchanged
        assert updated_task.status == TaskStatus.IN_PROGRESS

    def test_update_task_nonexistent(self, db: Session):
        """Test updating a non-existent task."""
        fake_id = uuid4()
        update_data = TaskUpdate(name="New Name")

        result = task_crud.update_task(db, fake_id, update_data)
        assert result is None

    def test_delete_task_existing(self, db: Session):
        """Test deleting an existing task."""
        # Create a task
        task_data = TaskCreate(name="To Delete", description="Will be deleted")
        created_task = task_crud.create_task(db, task_data)

        # Delete the task
        success = task_crud.delete_task(db, created_task.id)
        assert success is True

        # Verify it's deleted
        deleted_task = task_crud.get_task(db, created_task.id)
        assert deleted_task is None

    def test_delete_task_nonexistent(self, db: Session):
        """Test deleting a non-existent task."""
        fake_id = uuid4()
        success = task_crud.delete_task(db, fake_id)
        assert success is False

    def test_get_tasks_by_status(self, db: Session):
        """Test getting tasks by specific status."""
        # Create tasks with different statuses
        task1_data = TaskCreate(name="Task 1", status=TaskStatus.CREATED)
        task2_data = TaskCreate(name="Task 2", status=TaskStatus.CREATED)
        task3_data = TaskCreate(name="Task 3", status=TaskStatus.IN_PROGRESS)

        task_crud.create_task(db, task1_data)
        task_crud.create_task(db, task2_data)
        task_crud.create_task(db, task3_data)

        # Get tasks by status
        created_tasks = task_crud.get_tasks_by_status(db, TaskStatus.CREATED)
        assert len(created_tasks) == 2

        in_progress_tasks = task_crud.get_tasks_by_status(db, TaskStatus.IN_PROGRESS)
        assert len(in_progress_tasks) == 1

    def test_get_task_statistics(self, db: Session):
        """Test getting task statistics."""
        # Create tasks with different statuses
        task1_data = TaskCreate(name="Task 1", status=TaskStatus.CREATED)
        task2_data = TaskCreate(name="Task 2", status=TaskStatus.CREATED)
        task3_data = TaskCreate(name="Task 3", status=TaskStatus.IN_PROGRESS)
        task4_data = TaskCreate(name="Task 4", status=TaskStatus.COMPLETED)

        task_crud.create_task(db, task1_data)
        task_crud.create_task(db, task2_data)
        task_crud.create_task(db, task3_data)
        task_crud.create_task(db, task4_data)

        # Get statistics
        stats = task_crud.get_task_statistics(db)

        assert stats["total"] == 4
        assert stats["created"] == 2
        assert stats["in_progress"] == 1
        assert stats["completed"] == 1
