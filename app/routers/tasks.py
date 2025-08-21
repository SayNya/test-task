"""
FastAPI router for task management endpoints.
"""

import math
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.crud import task_crud
from app.database import get_db
from app.models import TaskStatus
from app.schemas import (
    ErrorResponse,
    TaskCreate,
    TaskListResponse,
    TaskResponse,
    TaskUpdate,
)

router = APIRouter()


@router.post(
    "/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
    description="Create a new task with name, description, and status",
    responses={
        201: {"description": "Task created successfully"},
        400: {"model": ErrorResponse, "description": "Validation error"},
        422: {"model": ErrorResponse, "description": "Unprocessable entity"},
    },
)
async def create_task(
    task_data: TaskCreate, db: Session = Depends(get_db)
) -> TaskResponse:
    """Create a new task."""
    try:
        task = task_crud.create_task(db, task_data)
        return TaskResponse.model_validate(task)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to create task: {str(e)}",
        )


@router.get(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    summary="Get a task by ID",
    description="Retrieve a specific task by its UUID",
    responses={
        200: {"description": "Task retrieved successfully"},
        404: {"model": ErrorResponse, "description": "Task not found"},
        422: {"model": ErrorResponse, "description": "Invalid UUID format"},
    },
)
async def get_task(task_id: UUID, db: Session = Depends(get_db)) -> TaskResponse:
    """Get a task by ID."""
    task = task_crud.get_task(db, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )
    return TaskResponse.model_validate(task)


@router.get(
    "/tasks",
    response_model=TaskListResponse,
    summary="Get a list of tasks",
    description="Retrieve a paginated list of tasks with optional filtering",
    responses={
        200: {"description": "Tasks retrieved successfully"},
        400: {"model": ErrorResponse, "description": "Invalid query parameters"},
    },
)
async def get_tasks(
    page: int = Query(1, ge=1, description="Page number (starting from 1)"),
    page_size: int = Query(10, ge=1, le=100, description="Number of items per page"),
    status: Optional[TaskStatus] = Query(None, description="Filter by task status"),
    search: Optional[str] = Query(
        None, description="Search in task name and description"
    ),
    db: Session = Depends(get_db),
) -> TaskListResponse:
    """Get a paginated list of tasks."""
    try:
        skip = (page - 1) * page_size
        tasks, total = task_crud.get_tasks(
            db=db, skip=skip, limit=page_size, status=status, search=search
        )

        total_pages = math.ceil(total / page_size) if total > 0 else 1

        return TaskListResponse(
            items=[TaskResponse.model_validate(task) for task in tasks],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to retrieve tasks: {str(e)}",
        )


@router.put(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    summary="Update a task",
    description="Update an existing task by its UUID",
    responses={
        200: {"description": "Task updated successfully"},
        404: {"model": ErrorResponse, "description": "Task not found"},
        400: {"model": ErrorResponse, "description": "Validation error"},
        422: {"model": ErrorResponse, "description": "Invalid UUID format"},
    },
)
async def update_task(
    task_id: UUID, task_data: TaskUpdate, db: Session = Depends(get_db)
) -> TaskResponse:
    """Update a task."""
    try:
        task = task_crud.update_task(db, task_id, task_data)
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task with id {task_id} not found",
            )
        return TaskResponse.model_validate(task)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to update task: {str(e)}",
        )


@router.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
    description="Delete a task by its UUID",
    responses={
        204: {"description": "Task deleted successfully"},
        404: {"model": ErrorResponse, "description": "Task not found"},
        422: {"model": ErrorResponse, "description": "Invalid UUID format"},
    },
)
async def delete_task(task_id: UUID, db: Session = Depends(get_db)):
    """Delete a task."""
    success = task_crud.delete_task(db, task_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )


@router.get(
    "/tasks/statistics/summary",
    summary="Get task statistics",
    description="Get summary statistics of all tasks by status",
    responses={200: {"description": "Statistics retrieved successfully"}},
)
async def get_task_statistics(db: Session = Depends(get_db)):
    """Get task statistics."""
    return task_crud.get_task_statistics(db)
