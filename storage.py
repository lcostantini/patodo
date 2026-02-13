"""Task storage and persistence layer."""
import json
from pathlib import Path
from typing import List, Optional
from models import Task, TaskStatus


class TaskStorage:
    """Handles task persistence to JSON file."""
    
    def __init__(self, filepath: str = "tasks.json"):
        """Initialize storage with a file path."""
        self.filepath = Path(filepath)
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """Create the storage file if it doesn't exist."""
        if not self.filepath.exists():
            self.filepath.write_text("[]")
    
    def load_tasks(self) -> List[Task]:
        """Load all tasks from storage."""
        try:
            data = json.loads(self.filepath.read_text())
            return [Task.from_dict(task_data) for task_data in data]
        except (json.JSONDecodeError, KeyError):
            return []
    
    def save_tasks(self, tasks: List[Task]):
        """Save all tasks to storage."""
        data = [task.to_dict() for task in tasks]
        self.filepath.write_text(json.dumps(data, indent=2))


class TaskManager:
    """Manages task operations."""
    
    def __init__(self, storage: TaskStorage):
        """Initialize with a storage backend."""
        self.storage = storage
        self.tasks = storage.load_tasks()
    
    def create_task(self, description: str, category: str) -> Task:
        """Create a new task."""
        task = Task(description=description, category=category)
        self.tasks.append(task)
        self.storage.save_tasks(self.tasks)
        return task
    
    def update_task(self, task_id: str, description: Optional[str] = None,
                   category: Optional[str] = None, status: Optional[TaskStatus] = None,
                   result_comment: Optional[str] = None) -> Optional[Task]:
        """Update an existing task."""
        task = self.get_task(task_id)
        if not task:
            return None
        
        if description is not None:
            task.description = description
        if category is not None:
            task.category = category
        if status is not None:
            task.status = status
        if result_comment is not None:
            task.result_comment = result_comment
        
        self.storage.save_tasks(self.tasks)
        return task
    
    def delete_task(self, task_id: str) -> bool:
        """Delete a task by ID."""
        task = self.get_task(task_id)
        if task:
            self.tasks.remove(task)
            self.storage.save_tasks(self.tasks)
            return True
        return False
    
    def get_task(self, task_id: str) -> Optional[Task]:
        """Get a task by ID."""
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None
    
    def search_tasks(self, category: Optional[str] = None,
                    status: Optional[TaskStatus] = None) -> List[Task]:
        """Search tasks by category and/or status."""
        results = self.tasks
        
        if category is not None:
            results = [t for t in results if t.category.lower() == category.lower()]
        
        if status is not None:
            results = [t for t in results if t.status == status]
        
        return results
    
    def get_all_tasks(self) -> List[Task]:
        """Get all tasks."""
        return self.tasks.copy()
    
    def get_all_categories(self) -> List[str]:
        """Get all unique categories."""
        return sorted(list(set(task.category for task in self.tasks)))
