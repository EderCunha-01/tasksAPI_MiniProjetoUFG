from datetime import datetime
from typing import Optional, List
from app.models.task import TaskCreate, TaskUpdate, TaskOut, TaskStatus, TaskPriority


class TaskRepository:
    """In-memory repository for Task persistence (MVP only)."""

    def __init__(self) -> None:
        """Initialize in-memory storage and task counter."""
        self._tasks: dict[int, dict] = {}
        self._next_id: int = 1

    def create(self, task_create: TaskCreate) -> TaskOut:
        """Create a new task and store in memory."""
        now = datetime.now()
        task_id = self._next_id
        self._next_id += 1

        task_data = {
            "id": task_id,
            "title": task_create.title,
            "description": task_create.description,
            "status": task_create.status,
            "priority": task_create.priority,
            "due_date": task_create.due_date,
            "assignee": task_create.assignee,
            "created_at": now,
            "updated_at": now,
        }

        self._tasks[task_id] = task_data
        return TaskOut(**task_data)

    def list(
        self,
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None,
        assignee: Optional[str] = None,
        limit: int = 10,
        offset: int = 0,
    ) -> tuple[List[TaskOut], int]:
        """List tasks with optional filters and pagination."""
        filtered_tasks = list(self._tasks.values())

        # Apply filters
        if status:
            filtered_tasks = [t for t in filtered_tasks if t["status"] == status]
        if priority:
            filtered_tasks = [t for t in filtered_tasks if t["priority"] == priority]
        if assignee:
            filtered_tasks = [t for t in filtered_tasks if t["assignee"] == assignee]

        total = len(filtered_tasks)

        # Apply pagination
        paginated_tasks = filtered_tasks[offset : offset + limit]

        return [TaskOut(**task) for task in paginated_tasks], total

    def get_by_id(self, task_id: int) -> Optional[TaskOut]:
        """Retrieve a task by ID."""
        task_data = self._tasks.get(task_id)
        if task_data:
            return TaskOut(**task_data)
        return None

    def update(self, task_id: int, task_update: TaskUpdate) -> Optional[TaskOut]:
        """Update a task by ID with provided fields."""
        task_data = self._tasks.get(task_id)
        if not task_data:
            return None

        # Update only provided fields
        update_dict = task_update.model_dump(exclude_unset=True)
        update_dict["updated_at"] = datetime.now()

        task_data.update(update_dict)
        self._tasks[task_id] = task_data

        return TaskOut(**task_data)

    def delete(self, task_id: int) -> bool:
        """Delete a task by ID."""
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False

    def clear(self) -> None:
        """Clear all tasks (useful for testing)."""
        self._tasks.clear()
        self._next_id = 1
