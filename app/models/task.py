from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class TaskStatus(str, Enum):
    """Task status enumeration."""
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


class TaskPriority(str, Enum):
    """Task priority enumeration."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class TaskCreate(BaseModel):
    """Model for creating a new task."""
    title: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Task title (required)"
    )
    description: Optional[str] = Field(
        None,
        max_length=2000,
        description="Task description (optional)"
    )
    status: TaskStatus = Field(
        TaskStatus.TODO,
        description="Task status (default: TODO)"
    )
    priority: TaskPriority = Field(
        TaskPriority.MEDIUM,
        description="Task priority (default: MEDIUM)"
    )
    due_date: Optional[datetime] = Field(
        None,
        description="Task due date (optional)"
    )
    assignee: Optional[str] = Field(
        None,
        max_length=100,
        description="Task assignee (optional)"
    )

    @field_validator("due_date")
    @classmethod
    def validate_due_date(cls, v: Optional[datetime]) -> Optional[datetime]:
        """Ensure due_date is not in the past."""
        if v and v < datetime.now():
            raise ValueError("due_date cannot be in the past")
        return v


class TaskUpdate(BaseModel):
    """Model for updating a task (all fields optional)."""
    title: Optional[str] = Field(
        None,
        min_length=1,
        max_length=255,
        description="Task title"
    )
    description: Optional[str] = Field(
        None,
        max_length=2000,
        description="Task description"
    )
    status: Optional[TaskStatus] = Field(
        None,
        description="Task status"
    )
    priority: Optional[TaskPriority] = Field(
        None,
        description="Task priority"
    )
    due_date: Optional[datetime] = Field(
        None,
        description="Task due date"
    )
    assignee: Optional[str] = Field(
        None,
        max_length=100,
        description="Task assignee"
    )

    @field_validator("due_date")
    @classmethod
    def validate_due_date(cls, v: Optional[datetime]) -> Optional[datetime]:
        """Ensure due_date is not in the past."""
        if v and v < datetime.now():
            raise ValueError("due_date cannot be in the past")
        return v


class TaskOut(BaseModel):
    """Model for task response (includes timestamps and id)."""
    id: int = Field(..., description="Task unique identifier")
    title: str = Field(..., description="Task title")
    description: Optional[str] = Field(None, description="Task description")
    status: TaskStatus = Field(..., description="Task status")
    priority: TaskPriority = Field(..., description="Task priority")
    due_date: Optional[datetime] = Field(None, description="Task due date")
    assignee: Optional[str] = Field(None, description="Task assignee")
    created_at: datetime = Field(..., description="Task creation timestamp")
    updated_at: datetime = Field(..., description="Task last update timestamp")

    model_config = {"from_attributes": True}
