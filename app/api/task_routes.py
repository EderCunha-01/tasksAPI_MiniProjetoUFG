from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional

from app.models.task import (
    TaskCreate,
    TaskUpdate,
    TaskOut,
    TaskStatus,
    TaskPriority,
)
from app.services.task_service import TaskService
from app.repositories.task_repository import TaskRepository


# Global repository and service instances for MVP
_repository = TaskRepository()
_service = TaskService(_repository)


def get_task_service() -> TaskService:
    """Dependency injection for TaskService."""
    return _service


router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.post("", response_model=TaskOut, status_code=201)
def create_task(
    task_create: TaskCreate,
    service: TaskService = Depends(get_task_service),
) -> TaskOut:
    """
    Create a new task.

    Returns:
        TaskOut: Created task with ID and timestamps (201 Created).
    """
    return service.create_task(task_create)


@router.get("", response_model=dict)
def list_tasks(
    status: Optional[TaskStatus] = Query(None, description="Filter by status"),
    priority: Optional[TaskPriority] = Query(None, description="Filter by priority"),
    assignee: Optional[str] = Query(None, description="Filter by assignee"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    service: TaskService = Depends(get_task_service),
) -> dict:
    """
    List tasks with optional filters and pagination.

    Returns:
        dict: Object with 'items' (list of TaskOut) and 'total' (int) count.
    """
    items, total = service.list_tasks(
        status=status,
        priority=priority,
        assignee=assignee,
        limit=limit,
        offset=offset,
    )
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{task_id}", response_model=TaskOut)
def get_task(
    task_id: int,
    service: TaskService = Depends(get_task_service),
) -> TaskOut:
    """
    Get a task by ID.

    Returns:
        TaskOut: Task details (200 OK) or 404 Not Found.

    Raises:
        HTTPException: 404 if task not found.
    """
    task = service.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return task


@router.put("/{task_id}", response_model=TaskOut)
def update_task(
    task_id: int,
    task_update: TaskUpdate,
    service: TaskService = Depends(get_task_service),
) -> TaskOut:
    """
    Update a task by ID (all fields optional).

    Returns:
        TaskOut: Updated task (200 OK) or 404 Not Found.

    Raises:
        HTTPException: 404 if task not found.
    """
    updated_task = service.update_task(task_id, task_update)
    if not updated_task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return updated_task


@router.patch("/{task_id}", response_model=TaskOut)
def patch_task(
    task_id: int,
    task_update: TaskUpdate,
    service: TaskService = Depends(get_task_service),
) -> TaskOut:
    """
    Partially update a task by ID (same as PUT for this API).

    Returns:
        TaskOut: Updated task (200 OK) or 404 Not Found.

    Raises:
        HTTPException: 404 if task not found.
    """
    updated_task = service.update_task(task_id, task_update)
    if not updated_task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return updated_task


@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    service: TaskService = Depends(get_task_service),
) -> None:
    """
    Delete a task by ID.

    Returns:
        None: 204 No Content on success or 404 Not Found.

    Raises:
        HTTPException: 404 if task not found.
    """
    deleted = service.delete_task(task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")


@router.post("/{task_id}/suggest-priority", response_model=dict)
def suggest_task_priority(
    task_id: int,
    service: TaskService = Depends(get_task_service),
) -> dict:
    """
    Suggest a priority for a task (does not persist the change).

    Returns:
        dict: Object with 'suggested_priority' (TaskPriority) or 404 Not Found.

    Raises:
        HTTPException: 404 if task not found.
    """
    suggested_priority = service.suggest_priority_for_task(task_id)
    if suggested_priority is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return {"suggested_priority": suggested_priority}
