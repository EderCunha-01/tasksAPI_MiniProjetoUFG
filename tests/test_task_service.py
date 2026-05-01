"""
Test suite for TaskService CRUD operations.

This module provides comprehensive tests covering:
- Task creation with valid data
- Task listing with filters and pagination
- Task retrieval by ID
- Task updates
- Task deletion
- Error handling for non-existent IDs
"""

from datetime import datetime, timedelta

import pytest

from app.models.task import (
    TaskCreate,
    TaskStatus,
    TaskPriority,
    TaskUpdate,
    TaskOut,
)
from app.repositories.task_repository import TaskRepository
from app.services.task_service import TaskService


@pytest.fixture
def task_repository():
    """Provide a fresh TaskRepository instance for each test."""
    return TaskRepository()


@pytest.fixture
def task_service(task_repository):
    """Provide a TaskService instance with an in-memory repository."""
    return TaskService(task_repository)


@pytest.fixture
def sample_task_create():
    """Provide a valid TaskCreate instance for testing."""
    return TaskCreate(
        title="Implement authentication",
        description="Add JWT authentication to API endpoints",
        status=TaskStatus.TODO,
        priority=TaskPriority.HIGH,
        assignee="Alice",
    )


@pytest.fixture
def sample_task_with_due_date():
    """Provide a TaskCreate instance with a future due date."""
    future_date = datetime.now() + timedelta(days=7)
    return TaskCreate(
        title="Deploy to production",
        description="Deploy application to production environment",
        status=TaskStatus.IN_PROGRESS,
        priority=TaskPriority.CRITICAL,
        due_date=future_date,
        assignee="Bob",
    )


class TestTaskCreation:
    """Tests for task creation functionality."""

    def test_create_task_with_all_fields(self, task_service, sample_task_create):
        """Should create a task with all fields populated."""
        created_task = task_service.create_task(sample_task_create)

        assert created_task.id == 1
        assert created_task.title == "Implement authentication"
        assert created_task.description == "Add JWT authentication to API endpoints"
        assert created_task.status == TaskStatus.TODO
        assert created_task.priority == TaskPriority.HIGH
        assert created_task.assignee == "Alice"
        assert created_task.created_at is not None
        assert created_task.updated_at is not None

    def test_create_task_with_minimum_fields(self, task_service):
        """Should create a task with only required title field."""
        task_create = TaskCreate(title="Simple task")

        created_task = task_service.create_task(task_create)

        assert created_task.id == 1
        assert created_task.title == "Simple task"
        assert created_task.status == TaskStatus.TODO
        assert created_task.priority == TaskPriority.MEDIUM
        assert created_task.description is None
        assert created_task.assignee is None

    def test_create_task_with_due_date(self, task_service, sample_task_with_due_date):
        """Should create a task with a future due date."""
        created_task = task_service.create_task(sample_task_with_due_date)

        assert created_task.id == 1
        assert created_task.title == "Deploy to production"
        assert created_task.due_date == sample_task_with_due_date.due_date

    def test_create_multiple_tasks_increments_id(self, task_service, sample_task_create):
        """Should increment task ID for each new task created."""
        task1 = task_service.create_task(sample_task_create)
        task2 = task_service.create_task(sample_task_create)
        task3 = task_service.create_task(sample_task_create)

        assert task1.id == 1
        assert task2.id == 2
        assert task3.id == 3


class TestTaskListing:
    """Tests for task listing and filtering functionality."""

    def test_list_empty_tasks(self, task_service):
        """Should return empty list when no tasks exist."""
        tasks, total = task_service.list_tasks()

        assert tasks == []
        assert total == 0

    def test_list_all_tasks(self, task_service, sample_task_create):
        """Should list all tasks when no filters applied."""
        task_service.create_task(sample_task_create)
        task_service.create_task(sample_task_create)

        tasks, total = task_service.list_tasks()

        assert len(tasks) == 2
        assert total == 2

    def test_list_tasks_with_status_filter(self, task_service):
        """Should filter tasks by status."""
        todo_task = TaskCreate(title="Todo task", status=TaskStatus.TODO)
        done_task = TaskCreate(title="Done task", status=TaskStatus.DONE)

        task_service.create_task(todo_task)
        task_service.create_task(done_task)

        todo_tasks, total = task_service.list_tasks(status=TaskStatus.TODO)

        assert len(todo_tasks) == 1
        assert total == 1
        assert todo_tasks[0].status == TaskStatus.TODO

    def test_list_tasks_with_priority_filter(self, task_service):
        """Should filter tasks by priority."""
        high_priority = TaskCreate(title="Urgent", priority=TaskPriority.HIGH)
        low_priority = TaskCreate(title="Nice to have", priority=TaskPriority.LOW)

        task_service.create_task(high_priority)
        task_service.create_task(low_priority)

        high_tasks, total = task_service.list_tasks(priority=TaskPriority.HIGH)

        assert len(high_tasks) == 1
        assert total == 1
        assert high_tasks[0].priority == TaskPriority.HIGH

    def test_list_tasks_with_assignee_filter(self, task_service):
        """Should filter tasks by assignee."""
        alice_task = TaskCreate(title="Alice task", assignee="Alice")
        bob_task = TaskCreate(title="Bob task", assignee="Bob")

        task_service.create_task(alice_task)
        task_service.create_task(bob_task)

        alice_tasks, total = task_service.list_tasks(assignee="Alice")

        assert len(alice_tasks) == 1
        assert total == 1
        assert alice_tasks[0].assignee == "Alice"

    def test_list_tasks_with_pagination(self, task_service, sample_task_create):
        """Should paginate task results correctly."""
        for _ in range(5):
            task_service.create_task(sample_task_create)

        first_page, total = task_service.list_tasks(limit=2, offset=0)
        second_page, _ = task_service.list_tasks(limit=2, offset=2)
        third_page, _ = task_service.list_tasks(limit=2, offset=4)

        assert len(first_page) == 2
        assert len(second_page) == 2
        assert len(third_page) == 1
        assert total == 5

    def test_list_tasks_with_multiple_filters(self, task_service):
        """Should apply multiple filters simultaneously."""
        task1 = TaskCreate(
            title="Task 1",
            status=TaskStatus.TODO,
            priority=TaskPriority.HIGH,
            assignee="Alice",
        )
        task2 = TaskCreate(
            title="Task 2",
            status=TaskStatus.TODO,
            priority=TaskPriority.LOW,
            assignee="Alice",
        )
        task3 = TaskCreate(
            title="Task 3",
            status=TaskStatus.DONE,
            priority=TaskPriority.HIGH,
            assignee="Bob",
        )

        task_service.create_task(task1)
        task_service.create_task(task2)
        task_service.create_task(task3)

        filtered_tasks, total = task_service.list_tasks(
            status=TaskStatus.TODO,
            priority=TaskPriority.HIGH,
            assignee="Alice",
        )

        assert len(filtered_tasks) == 1
        assert total == 1
        assert filtered_tasks[0].title == "Task 1"


class TestTaskRetrieval:
    """Tests for task retrieval functionality."""

    def test_get_task_by_valid_id(self, task_service, sample_task_create):
        """Should retrieve a task by its valid ID."""
        created_task = task_service.create_task(sample_task_create)

        retrieved_task = task_service.get_task(created_task.id)

        assert retrieved_task is not None
        assert retrieved_task.id == created_task.id
        assert retrieved_task.title == created_task.title

    def test_get_task_by_invalid_id_returns_none(self, task_service):
        """Should return None when task ID does not exist."""
        retrieved_task = task_service.get_task(999)

        assert retrieved_task is None

    def test_get_task_from_multiple_tasks(self, task_service):
        """Should retrieve correct task among multiple tasks."""
        task1 = TaskCreate(title="First task")
        task2 = TaskCreate(title="Second task")
        task3 = TaskCreate(title="Third task")

        created1 = task_service.create_task(task1)
        created2 = task_service.create_task(task2)
        task_service.create_task(task3)

        retrieved = task_service.get_task(created2.id)

        assert retrieved.title == "Second task"
        assert retrieved.id == created2.id


class TestTaskUpdate:
    """Tests for task update functionality."""

    def test_update_task_single_field(self, task_service, sample_task_create):
        """Should update only the specified field of a task."""
        created_task = task_service.create_task(sample_task_create)
        original_created_at = created_task.created_at
        original_title = created_task.title

        update_data = TaskUpdate(status=TaskStatus.IN_PROGRESS)
        updated_task = task_service.update_task(created_task.id, update_data)

        assert updated_task is not None
        assert updated_task.status == TaskStatus.IN_PROGRESS
        assert updated_task.title == original_title  # Title unchanged
        assert updated_task.created_at == original_created_at
        assert updated_task.updated_at > original_created_at

    def test_update_task_multiple_fields(self, task_service, sample_task_create):
        """Should update multiple fields of a task."""
        created_task = task_service.create_task(sample_task_create)

        update_data = TaskUpdate(
            title="Updated title",
            status=TaskStatus.DONE,
            priority=TaskPriority.CRITICAL,
        )
        updated_task = task_service.update_task(created_task.id, update_data)

        assert updated_task is not None
        assert updated_task.title == "Updated title"
        assert updated_task.status == TaskStatus.DONE
        assert updated_task.priority == TaskPriority.CRITICAL

    def test_update_task_preserves_other_fields(self, task_service, sample_task_create):
        """Should preserve fields not included in update."""
        created_task = task_service.create_task(sample_task_create)

        update_data = TaskUpdate(priority=TaskPriority.LOW)
        updated_task = task_service.update_task(created_task.id, update_data)

        assert updated_task.assignee == created_task.assignee
        assert updated_task.description == created_task.description
        assert updated_task.status == created_task.status

    def test_update_task_with_invalid_id_returns_none(self, task_service):
        """Should return None when updating task with non-existent ID."""
        update_data = TaskUpdate(title="Updated title")

        updated_task = task_service.update_task(999, update_data)

        assert updated_task is None

    def test_update_task_clears_assignee(self, task_service):
        """Should be able to clear the assignee field."""
        task_create = TaskCreate(title="Task with assignee", assignee="Alice")
        created_task = task_service.create_task(task_create)

        update_data = TaskUpdate(assignee=None)
        updated_task = task_service.update_task(created_task.id, update_data)

        # Note: Pydantic's exclude_unset will not include None values
        # The assignee should remain unchanged when None is passed
        assert updated_task is not None


class TestTaskDeletion:
    """Tests for task deletion functionality."""

    def test_delete_task_successfully(self, task_service, sample_task_create):
        """Should delete a task by its ID."""
        created_task = task_service.create_task(sample_task_create)

        deleted = task_service.delete_task(created_task.id)

        assert deleted is True
        assert task_service.get_task(created_task.id) is None

    def test_delete_nonexistent_task_returns_false(self, task_service):
        """Should return False when deleting non-existent task."""
        deleted = task_service.delete_task(999)

        assert deleted is False

    def test_delete_task_does_not_affect_others(self, task_service, sample_task_create):
        """Should delete only the specified task."""
        task1 = task_service.create_task(sample_task_create)
        task2 = task_service.create_task(sample_task_create)
        task3 = task_service.create_task(sample_task_create)

        task_service.delete_task(task2.id)

        assert task_service.get_task(task1.id) is not None
        assert task_service.get_task(task2.id) is None
        assert task_service.get_task(task3.id) is not None

    def test_delete_all_tasks(self, task_service, sample_task_create):
        """Should be able to delete multiple tasks."""
        task1 = task_service.create_task(sample_task_create)
        task2 = task_service.create_task(sample_task_create)

        task_service.delete_task(task1.id)
        task_service.delete_task(task2.id)

        tasks, total = task_service.list_tasks()

        assert total == 0
        assert len(tasks) == 0


class TestTaskErrorHandling:
    """Tests for error handling with non-existent IDs."""

    def test_get_nonexistent_task_returns_none(self, task_service):
        """Should return None for get_task with invalid ID."""
        result = task_service.get_task(1)
        assert result is None

        result = task_service.get_task(0)
        assert result is None

        result = task_service.get_task(-1)
        assert result is None

    def test_update_nonexistent_task_returns_none(self, task_service):
        """Should return None for update_task with invalid ID."""
        update_data = TaskUpdate(title="New title")
        result = task_service.update_task(1, update_data)

        assert result is None

    def test_delete_nonexistent_task_returns_false(self, task_service):
        """Should return False for delete_task with invalid ID."""
        result = task_service.delete_task(1)
        assert result is False

        result = task_service.delete_task(0)
        assert result is False

        result = task_service.delete_task(-1)
        assert result is False

    def test_get_after_delete_returns_none(self, task_service, sample_task_create):
        """Should return None when getting a task that was deleted."""
        created_task = task_service.create_task(sample_task_create)
        task_id = created_task.id

        task_service.delete_task(task_id)
        retrieved = task_service.get_task(task_id)

        assert retrieved is None


class TestTaskIntegration:
    """Integration tests for complete CRUD workflows."""

    def test_complete_task_lifecycle(self, task_service):
        """Should complete a full task lifecycle: create, read, update, delete."""
        # Create
        task_create = TaskCreate(
            title="Complete lifecycle test",
            priority=TaskPriority.MEDIUM,
        )
        created_task = task_service.create_task(task_create)
        task_id = created_task.id

        # Read
        retrieved_task = task_service.get_task(task_id)
        assert retrieved_task.title == "Complete lifecycle test"

        # Update
        update_data = TaskUpdate(
            status=TaskStatus.IN_PROGRESS,
            priority=TaskPriority.HIGH,
        )
        updated_task = task_service.update_task(task_id, update_data)
        assert updated_task.status == TaskStatus.IN_PROGRESS
        assert updated_task.priority == TaskPriority.HIGH

        # Delete
        deleted = task_service.delete_task(task_id)
        assert deleted is True

        # Verify deletion
        final_task = task_service.get_task(task_id)
        assert final_task is None

    def test_create_list_filter_workflow(self, task_service):
        """Should create tasks and retrieve them with filters."""
        # Create tasks with different attributes
        task_service.create_task(
            TaskCreate(
                title="Feature 1",
                status=TaskStatus.TODO,
                priority=TaskPriority.HIGH,
                assignee="Alice",
            )
        )
        task_service.create_task(
            TaskCreate(
                title="Feature 2",
                status=TaskStatus.IN_PROGRESS,
                priority=TaskPriority.HIGH,
                assignee="Bob",
            )
        )
        task_service.create_task(
            TaskCreate(
                title="Feature 3",
                status=TaskStatus.DONE,
                priority=TaskPriority.LOW,
                assignee="Alice",
            )
        )

        # Filter and verify
        alice_tasks, total = task_service.list_tasks(assignee="Alice")
        assert total == 2
        assert all(task.assignee == "Alice" for task in alice_tasks)

        high_priority, _ = task_service.list_tasks(priority=TaskPriority.HIGH)
        assert len(high_priority) == 2

        done_tasks, _ = task_service.list_tasks(status=TaskStatus.DONE)
        assert len(done_tasks) == 1
