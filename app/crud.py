"""
CRUD operations for task management.
"""

from typing import List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.models import Task, TaskStatus
from app.schemas import TaskCreate, TaskUpdate


class TaskCRUD:
    """CRUD operations for Task model."""

    def create_task(self, db: Session, task_data: TaskCreate) -> Task:
        """
        Create a new task.

        Args:
            db: Database session
            task_data: Task creation data

        Returns:
            Task: Created task instance
        """
        db_task = Task(
            name=task_data.name,
            description=task_data.description,
            status=task_data.status,
        )
        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        return db_task

    def get_task(self, db: Session, task_id: UUID) -> Optional[Task]:
        """
        Get a task by ID.

        Args:
            db: Database session
            task_id: Task UUID

        Returns:
            Task or None: Task instance if found, None otherwise
        """
        return db.query(Task).filter(Task.id == task_id).first()

    def get_tasks(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 100,
        status: Optional[TaskStatus] = None,
        search: Optional[str] = None,
    ) -> tuple[List[Task], int]:
        """
        Get a list of tasks with pagination and filtering.

        Args:
            db: Database session
            skip: Number of tasks to skip
            limit: Maximum number of tasks to return
            status: Filter by task status
            search: Search in task name and description

        Returns:
            tuple: (list of tasks, total count)
        """
        query = db.query(Task)

        # Apply filters
        if status:
            query = query.filter(Task.status == status)

        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                Task.name.ilike(search_pattern) | Task.description.ilike(search_pattern)
            )

        # Get total count before pagination
        total = query.count()

        # Apply pagination and ordering
        tasks = query.order_by(Task.created_at.desc()).offset(skip).limit(limit).all()

        return tasks, total

    def update_task(
        self, db: Session, task_id: UUID, task_data: TaskUpdate
    ) -> Optional[Task]:
        """
        Update a task.

        Args:
            db: Database session
            task_id: Task UUID
            task_data: Task update data

        Returns:
            Task or None: Updated task instance if found, None otherwise
        """
        db_task = self.get_task(db, task_id)
        if not db_task:
            return None

        # Update only provided fields
        update_data = task_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_task, field, value)

        db.commit()
        db.refresh(db_task)
        return db_task

    def delete_task(self, db: Session, task_id: UUID) -> bool:
        """
        Delete a task.

        Args:
            db: Database session
            task_id: Task UUID

        Returns:
            bool: True if task was deleted, False if not found
        """
        db_task = self.get_task(db, task_id)
        if not db_task:
            return False

        db.delete(db_task)
        db.commit()
        return True

    def get_tasks_by_status(self, db: Session, status: TaskStatus) -> List[Task]:
        """
        Get all tasks with a specific status.

        Args:
            db: Database session
            status: Task status to filter by

        Returns:
            List[Task]: List of tasks with the specified status
        """
        return db.query(Task).filter(Task.status == status).all()

    def get_task_statistics(self, db: Session) -> dict:
        """
        Get task statistics.

        Args:
            db: Database session

        Returns:
            dict: Statistics including total, created, in_progress, completed counts
        """
        total = db.query(Task).count()
        created = db.query(Task).filter(Task.status == TaskStatus.CREATED).count()
        in_progress = (
            db.query(Task).filter(Task.status == TaskStatus.IN_PROGRESS).count()
        )
        completed = db.query(Task).filter(Task.status == TaskStatus.COMPLETED).count()

        return {
            "total": total,
            "created": created,
            "in_progress": in_progress,
            "completed": completed,
        }


# Create a global instance
task_crud = TaskCRUD()
