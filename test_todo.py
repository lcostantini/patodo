"""Unit tests for the todo application."""
import pytest
import json
from pathlib import Path
from datetime import datetime
from models import Task, TaskStatus
from storage import TaskStorage, TaskManager


class TestTask:
    """Test the Task model."""
    
    def test_task_creation(self):
        """Test creating a task with default values."""
        task = Task(description="Test task", category="work")
        assert task.description == "Test task"
        assert task.category == "work"
        assert task.status == TaskStatus.TODO
        assert task.result_comment is None
        assert isinstance(task.id, str)
        assert isinstance(task.timestamp, datetime)
    
    def test_task_to_dict(self):
        """Test converting task to dictionary."""
        task = Task(description="Test", category="work", status=TaskStatus.DONE)
        data = task.to_dict()
        assert data["description"] == "Test"
        assert data["category"] == "work"
        assert data["status"] == "done"
        assert "id" in data
        assert "timestamp" in data
    
    def test_task_from_dict(self):
        """Test creating task from dictionary."""
        data = {
            "id": "test-id",
            "description": "Test",
            "category": "work",
            "status": "in-progress",
            "timestamp": datetime.now().isoformat(),
            "result_comment": "Done well"
        }
        task = Task.from_dict(data)
        assert task.id == "test-id"
        assert task.description == "Test"
        assert task.status == TaskStatus.IN_PROGRESS
        assert task.result_comment == "Done well"


class TestTaskStorage:
    """Test the TaskStorage class."""
    
    @pytest.fixture
    def temp_storage(self, tmp_path):
        """Create a temporary storage instance."""
        filepath = tmp_path / "test_tasks.json"
        return TaskStorage(str(filepath))
    
    def test_storage_initialization(self, temp_storage):
        """Test storage file is created on init."""
        assert temp_storage.filepath.exists()
    
    def test_save_and_load_tasks(self, temp_storage):
        """Test saving and loading tasks."""
        tasks = [
            Task(description="Task 1", category="work"),
            Task(description="Task 2", category="personal")
        ]
        temp_storage.save_tasks(tasks)
        loaded_tasks = temp_storage.load_tasks()
        
        assert len(loaded_tasks) == 2
        assert loaded_tasks[0].description == "Task 1"
        assert loaded_tasks[1].category == "personal"
    
    def test_load_empty_storage(self, temp_storage):
        """Test loading from empty storage."""
        tasks = temp_storage.load_tasks()
        assert tasks == []
    
    def test_load_corrupted_storage(self, temp_storage):
        """Test loading from corrupted storage."""
        temp_storage.filepath.write_text("invalid json")
        tasks = temp_storage.load_tasks()
        assert tasks == []


class TestTaskManager:
    """Test the TaskManager class."""
    
    @pytest.fixture
    def temp_manager(self, tmp_path):
        """Create a temporary task manager."""
        filepath = tmp_path / "test_tasks.json"
        storage = TaskStorage(str(filepath))
        return TaskManager(storage)
    
    def test_create_task(self, temp_manager):
        """Test creating a new task."""
        task = temp_manager.create_task("New task", "work")
        assert task.description == "New task"
        assert task.category == "work"
        assert len(temp_manager.tasks) == 1
    
    def test_update_task(self, temp_manager):
        """Test updating a task."""
        task = temp_manager.create_task("Original", "work")
        updated = temp_manager.update_task(
            task.id,
            description="Updated",
            status=TaskStatus.DONE,
            result_comment="Completed"
        )
        
        assert updated.description == "Updated"
        assert updated.status == TaskStatus.DONE
        assert updated.result_comment == "Completed"
    
    def test_update_nonexistent_task(self, temp_manager):
        """Test updating a task that doesn't exist."""
        result = temp_manager.update_task("fake-id", description="Test")
        assert result is None
    
    def test_delete_task(self, temp_manager):
        """Test deleting a task."""
        task = temp_manager.create_task("To delete", "work")
        assert len(temp_manager.tasks) == 1
        
        result = temp_manager.delete_task(task.id)
        assert result is True
        assert len(temp_manager.tasks) == 0
    
    def test_delete_nonexistent_task(self, temp_manager):
        """Test deleting a task that doesn't exist."""
        result = temp_manager.delete_task("fake-id")
        assert result is False
    
    def test_get_task(self, temp_manager):
        """Test retrieving a task by ID."""
        task = temp_manager.create_task("Find me", "work")
        found = temp_manager.get_task(task.id)
        assert found is not None
        assert found.description == "Find me"
    
    def test_search_by_category(self, temp_manager):
        """Test searching tasks by category."""
        temp_manager.create_task("Work task", "work")
        temp_manager.create_task("Personal task", "personal")
        temp_manager.create_task("Another work task", "work")
        
        results = temp_manager.search_tasks(category="work")
        assert len(results) == 2
        assert all(t.category == "work" for t in results)
    
    def test_search_by_status(self, temp_manager):
        """Test searching tasks by status."""
        task1 = temp_manager.create_task("Task 1", "work")
        task2 = temp_manager.create_task("Task 2", "work")
        temp_manager.update_task(task2.id, status=TaskStatus.DONE)
        
        results = temp_manager.search_tasks(status=TaskStatus.DONE)
        assert len(results) == 1
        assert results[0].id == task2.id
    
    def test_search_by_category_and_status(self, temp_manager):
        """Test searching by both category and status."""
        task1 = temp_manager.create_task("Task 1", "work")
        task2 = temp_manager.create_task("Task 2", "personal")
        temp_manager.update_task(task1.id, status=TaskStatus.DONE)
        temp_manager.update_task(task2.id, status=TaskStatus.DONE)
        
        results = temp_manager.search_tasks(category="work", status=TaskStatus.DONE)
        assert len(results) == 1
        assert results[0].category == "work"
    
    def test_search_case_insensitive_category(self, temp_manager):
        """Test that category search is case-insensitive."""
        temp_manager.create_task("Task 1", "Work")
        results = temp_manager.search_tasks(category="work")
        assert len(results) == 1
    
    def test_get_all_tasks(self, temp_manager):
        """Test getting all tasks."""
        temp_manager.create_task("Task 1", "work")
        temp_manager.create_task("Task 2", "personal")
        
        all_tasks = temp_manager.get_all_tasks()
        assert len(all_tasks) == 2
    
    def test_get_all_categories(self, temp_manager):
        """Test getting all unique categories."""
        temp_manager.create_task("Task 1", "work")
        temp_manager.create_task("Task 2", "personal")
        temp_manager.create_task("Task 3", "work")
        
        categories = temp_manager.get_all_categories()
        assert len(categories) == 2
        assert "work" in categories
        assert "personal" in categories
        assert categories == sorted(categories)  # Should be sorted
    
    def test_persistence(self, tmp_path):
        """Test that tasks persist across manager instances."""
        filepath = tmp_path / "test_tasks.json"
        
        # Create and save tasks
        storage1 = TaskStorage(str(filepath))
        manager1 = TaskManager(storage1)
        manager1.create_task("Persistent task", "work")
        
        # Load in new manager
        storage2 = TaskStorage(str(filepath))
        manager2 = TaskManager(storage2)
        
        assert len(manager2.tasks) == 1
        assert manager2.tasks[0].description == "Persistent task"


class TestTaskStatus:
    """Test the TaskStatus enum."""
    
    def test_status_values(self):
        """Test that status enum has correct values."""
        assert TaskStatus.TODO.value == "todo"
        assert TaskStatus.IN_PROGRESS.value == "in-progress"
        assert TaskStatus.DONE.value == "done"
        assert TaskStatus.CANCELLED.value == "cancelled"
    
    def test_status_from_string(self):
        """Test creating status from string value."""
        status = TaskStatus("done")
        assert status == TaskStatus.DONE
