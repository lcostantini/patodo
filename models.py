"""Data models for the todo application."""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional
import uuid


class TaskStatus(Enum):
    """Available task statuses."""
    TODO = "todo"
    IN_PROGRESS = "in-progress"
    DONE = "done"
    CANCELLED = "cancelled"


@dataclass
class Task:
    """Represents a todo task."""
    description: str
    category: str
    status: TaskStatus = TaskStatus.TODO
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=datetime.now)
    result_comment: Optional[str] = None

    def to_dict(self) -> dict:
        """Convert task to dictionary for serialization."""
        return {
            "id": self.id,
            "description": self.description,
            "category": self.category,
            "status": self.status.value,
            "timestamp": self.timestamp.isoformat(),
            "result_comment": self.result_comment
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """Create task from dictionary."""
        return cls(
            id=data["id"],
            description=data["description"],
            category=data["category"],
            status=TaskStatus(data["status"]),
            timestamp=datetime.fromisoformat(data["timestamp"]),
            result_comment=data.get("result_comment")
        )
