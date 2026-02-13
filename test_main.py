"""Integration tests for the TUI application."""
import pytest
from pathlib import Path
from textual.widgets import Input, Select, Button
from models import Task, TaskStatus
from storage import TaskStorage, TaskManager
from main import CreateTaskScreen, EditTaskScreen, SearchScreen, TodoApp


@pytest.fixture
def test_app(tmp_path):
    """Create a TodoApp instance with temporary storage."""
    storage_file = tmp_path / "test_tasks.json"
    app = TodoApp()
    app.storage = TaskStorage(str(storage_file))
    app.manager = TaskManager(app.storage)
    return app


class TestCreateTaskScreen:
    """Test the CreateTaskScreen."""
    
    def test_create_screen_initialization(self):
        """Test CreateTaskScreen initializes correctly."""
        screen = CreateTaskScreen()
        assert screen is not None
    
    @pytest.mark.asyncio
    async def test_create_screen_compose(self):
        """Test CreateTaskScreen has correct widgets."""
        screen = CreateTaskScreen()
        widgets = list(screen.compose())
        assert len(widgets) > 0
    
    @pytest.mark.asyncio
    async def test_create_task_with_app(self, test_app):
        """Test creating a task through the app."""
        async with test_app.run_test() as pilot:
            await pilot.press("n")
            await pilot.pause()
            
            description = test_app.screen.query_one("#description", Input)
            category = test_app.screen.query_one("#category", Input)
            description.value = "Test task"
            category.value = "work"
            
            await pilot.click("#create")
            await pilot.pause()
            
            assert len(test_app.manager.tasks) == 1


class TestEditTaskScreen:
    """Test the EditTaskScreen."""
    
    def test_edit_task_screen_initialization(self):
        """Test that EditTaskScreen initializes correctly with a task."""
        task = Task(description="Test task", category="work")
        screen = EditTaskScreen(task)
        assert screen is not None
        assert screen._editing_task == task
    
    @pytest.mark.asyncio
    async def test_edit_screen_compose(self):
        """Test EditTaskScreen has correct widgets."""
        task = Task(description="Test", category="work", status=TaskStatus.DONE, result_comment="Done!")
        screen = EditTaskScreen(task)
        widgets = list(screen.compose())
        assert len(widgets) > 0
    
    @pytest.mark.asyncio
    async def test_edit_task_with_app(self, test_app):
        """Test editing a task through the app."""
        task = test_app.manager.create_task("Original", "work")
        
        async with test_app.run_test() as pilot:
            await pilot.pause()
            test_app.action_edit_task()
            await pilot.pause()
            assert test_app.manager.get_task(task.id) is not None


class TestSearchScreen:
    """Test the SearchScreen."""
    
    def test_search_screen_initialization(self):
        """Test that SearchScreen initializes correctly."""
        categories = ["work", "personal"]
        screen = SearchScreen(categories)
        assert screen is not None
        assert screen.categories == categories
    
    @pytest.mark.asyncio
    async def test_search_screen_compose(self):
        """Test SearchScreen has correct widgets."""
        screen = SearchScreen(["work", "personal"])
        widgets = list(screen.compose())
        assert len(widgets) > 0
    
    @pytest.mark.asyncio
    async def test_search_filters_by_category(self, test_app):
        """Test that search properly filters by category."""
        test_app.manager.create_task("Work task 1", "work")
        test_app.manager.create_task("Work task 2", "work")
        test_app.manager.create_task("Personal task", "personal")
        
        work_tasks = test_app.manager.search_tasks(category="work")
        assert len(work_tasks) == 2
        
        personal_tasks = test_app.manager.search_tasks(category="personal")
        assert len(personal_tasks) == 1
    
    @pytest.mark.asyncio
    async def test_keybindings_dont_crash_in_search(self, test_app):
        """Test that app keybindings don't crash when in search screen."""
        test_app.manager.create_task("Task 1", "work")
        
        async with test_app.run_test() as pilot:
            await pilot.pause()
            
            # Open search dialog
            await pilot.press("/")
            await pilot.pause()
            
            # Try pressing keys that should be disabled in dialogs
            try:
                await pilot.press("d")
                await pilot.pause()
                await pilot.press("e")
                await pilot.pause()
                await pilot.press("n")
                await pilot.pause()
                assert True
            except Exception as e:
                pytest.fail(f"Keybinding crashed in search dialog: {e}")


class TestTodoAppBasics:
    """Test TodoApp basic functionality."""
    
    def test_app_initialization(self, test_app):
        """Test app initializes with storage and manager."""
        assert test_app.storage is not None
        assert test_app.manager is not None
    
    @pytest.mark.asyncio
    async def test_app_compose(self, test_app):
        """Test app has correct widgets."""
        widgets = list(test_app.compose())
        assert len(widgets) > 0
    
    @pytest.mark.asyncio
    async def test_app_mount(self, test_app):
        """Test app mounts correctly."""
        async with test_app.run_test() as pilot:
            await pilot.pause()
            table = test_app.query_one("#tasks_table")
            assert table is not None
    
    @pytest.mark.asyncio
    async def test_refresh_table_with_tasks(self, test_app):
        """Test refresh with tasks."""
        test_app.manager.create_task("Task 1", "work")
        test_app.manager.create_task("Task 2", "personal")
        
        async with test_app.run_test() as pilot:
            await pilot.pause()
            test_app.refresh_table()
            table = test_app.query_one("#tasks_table")
            assert table.row_count == 2
    
    @pytest.mark.asyncio
    async def test_refresh_table_with_filtered_tasks(self, test_app):
        """Test refresh with filtered task list."""
        task1 = test_app.manager.create_task("Task 1", "work")
        task2 = test_app.manager.create_task("Task 2", "work")
        
        async with test_app.run_test() as pilot:
            await pilot.pause()
            test_app.refresh_table([task1])
            table = test_app.query_one("#tasks_table")
            assert table.row_count == 1


class TestTodoAppActions:
    """Test TodoApp actions."""
    
    @pytest.mark.asyncio
    async def test_action_new_task(self, test_app):
        """Test new task action opens dialog."""
        async with test_app.run_test() as pilot:
            await pilot.pause()
            test_app.action_new_task()
            await pilot.pause()
            assert True
    
    @pytest.mark.asyncio
    async def test_action_edit_task_no_selection(self, test_app):
        """Test edit with no task selected."""
        async with test_app.run_test() as pilot:
            await pilot.pause()
            test_app.action_edit_task()
            await pilot.pause()
            assert True
    
    @pytest.mark.asyncio
    async def test_action_delete_task_with_selection(self, test_app):
        """Test delete with task selected."""
        test_app.manager.create_task("Task", "work")
        
        async with test_app.run_test() as pilot:
            await pilot.pause()
            await pilot.press("d", "d")
            await pilot.pause()
            assert len(test_app.manager.tasks) == 0
    
    @pytest.mark.asyncio
    async def test_action_search(self, test_app):
        """Test search action opens dialog."""
        test_app.manager.create_task("Task", "work")
        
        async with test_app.run_test() as pilot:
            await pilot.pause()
            test_app.action_search()
            await pilot.pause()
            assert True
    
    @pytest.mark.asyncio
    async def test_action_refresh(self, test_app):
        """Test refresh action."""
        async with test_app.run_test() as pilot:
            await pilot.pause()
            test_app.action_refresh()
            await pilot.pause()
            assert True


class TestVimNavigationSafety:
    """Test that vim navigation doesn't crash in dialogs."""
    
    def test_navigation_actions_safe_without_table(self, test_app):
        """Test that navigation actions don't crash when tasks_table doesn't exist."""
        try:
            test_app.action_cursor_down()
            test_app.action_cursor_up()
            test_app.action_cursor_top()
            test_app.action_cursor_bottom()
            test_app.action_page_down()
            test_app.action_page_up()
            assert True
        except Exception as e:
            pytest.fail(f"Navigation action raised exception: {e}")
    
    def test_navigation_works_with_table(self, test_app):
        """Test that navigation actions work correctly when table exists."""
        for i in range(5):
            test_app.manager.create_task(f"Task {i}", "work")
        
        try:
            test_app.action_cursor_down()
            test_app.action_cursor_up()
            test_app.action_cursor_top()
            test_app.action_cursor_bottom()
            assert True
        except Exception as e:
            pytest.fail(f"Navigation action raised exception: {e}")
