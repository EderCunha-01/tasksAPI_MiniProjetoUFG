from typing import Optional, List
from app.models.task import (
    TaskCreate,
    TaskUpdate,
    TaskOut,
    TaskStatus,
    TaskPriority,
)
from app.repositories.task_repository import TaskRepository
from app.services.priority_advisor import PriorityAdvisor


class TaskService:
    """Business logic layer for task management."""

    def __init__(self, repository: TaskRepository) -> None:
        """Initialize service with repository dependency."""
        self.repository = repository
        self.priority_advisor = PriorityAdvisor()

    def create_task(self, task_create: TaskCreate) -> TaskOut:
        """Create a new task through repository."""
        return self.repository.create(task_create)

    def list_tasks(
        self,
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None,
        assignee: Optional[str] = None,
        limit: int = 10,
        offset: int = 0,
    ) -> tuple[List[TaskOut], int]:
        """List tasks with filters and pagination."""
        return self.repository.list(
            status=status,
            priority=priority,
            assignee=assignee,
            limit=limit,
            offset=offset,
        )

    def get_task(self, task_id: int) -> Optional[TaskOut]:
        """Get a task by ID."""
        return self.repository.get_by_id(task_id)

    def update_task(self, task_id: int, task_update: TaskUpdate) -> Optional[TaskOut]:
        """Update a task by ID."""
        return self.repository.update(task_id, task_update)

    def delete_task(self, task_id: int) -> bool:
        """Delete a task by ID."""
        return self.repository.delete(task_id)

    def suggest_priority_for_task(self, task_id: int) -> Optional[TaskPriority]:
        """
        Suggest a priority for a task without persisting the change.
        Returns suggested priority or None if task not found.
        """
        task = self.repository.get_by_id(task_id)
        if not task:
            return None

        return self.priority_advisor.suggest_priority(task)

    def apply_suggested_priority(self, task_id: int) -> Optional[TaskOut]:
        """
        Get a task, suggest priority, and apply it (update task).
        Returns updated task or None if task not found.
        """
        task = self.repository.get_by_id(task_id)
        if not task:
            return None

        suggested_priority = self.priority_advisor.suggest_priority(task)
        update_data = TaskUpdate(priority=suggested_priority)

        return self.repository.update(task_id, update_data)
