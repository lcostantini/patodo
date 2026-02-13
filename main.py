"""Main TUI application for todo task management."""
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Header, Footer, Button, Input, Select, Static, DataTable, Label
from textual.screen import Screen
from textual.binding import Binding
from models import TaskStatus
from storage import TaskStorage, TaskManager


class CreateTaskScreen(Screen):
    """Screen for creating a new task."""
    
    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]
    
    def compose(self) -> ComposeResult:
        """Create child widgets for the screen."""
        yield Header()
        yield Container(
            Label("Create New Task", id="title"),
            Input(placeholder="Task description", id="description"),
            Input(placeholder="Category", id="category"),
            Horizontal(
                Button("Create", variant="success", id="create"),
                Button("Cancel", variant="default", id="cancel"),
                id="buttons"
            ),
            id="dialog"
        )
        yield Footer()
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press events."""
        if event.button.id == "create":
            description = self.query_one("#description", Input).value
            category = self.query_one("#category", Input).value
            
            if description and category:
                self.dismiss((description, category))
            else:
                self.notify("Please fill in all fields", severity="warning")
        elif event.button.id == "cancel":
            self.action_cancel()
    
    def action_cancel(self) -> None:
        """Cancel and return to main screen."""
        self.dismiss(None)


class EditTaskScreen(Screen):
    """Screen for editing an existing task."""
    
    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]
    
    def __init__(self, task, *args, **kwargs):
        """Initialize with the task to edit."""
        super().__init__(*args, **kwargs)
        self._editing_task = task
    
    def compose(self) -> ComposeResult:
        """Create child widgets for the screen."""
        yield Header()
        yield Container(
            Label("Edit Task", id="title"),
            Input(placeholder="Task description", id="description", value=self._editing_task.description),
            Input(placeholder="Category", id="category", value=self._editing_task.category),
            Select(
                [(status.value, status) for status in TaskStatus],
                value=self._editing_task.status,
                id="status"
            ),
            Input(
                placeholder="Result comment (for done tasks)",
                id="result_comment",
                value=self._editing_task.result_comment or ""
            ),
            Horizontal(
                Button("Update", variant="success", id="update"),
                Button("Cancel", variant="default", id="cancel"),
                id="buttons"
            ),
            id="dialog"
        )
        yield Footer()
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press events."""
        if event.button.id == "update":
            description = self.query_one("#description", Input).value
            category = self.query_one("#category", Input).value
            status = self.query_one("#status", Select).value
            result_comment = self.query_one("#result_comment", Input).value
            
            if description and category:
                self.dismiss({
                    "description": description,
                    "category": category,
                    "status": status,
                    "result_comment": result_comment if result_comment else None
                })
            else:
                self.notify("Please fill in description and category", severity="warning")
        elif event.button.id == "cancel":
            self.action_cancel()
    
    def action_cancel(self) -> None:
        """Cancel and return to main screen."""
        self.dismiss(None)


class SearchScreen(Screen):
    """Screen for searching tasks."""
    
    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
        Binding("j", "focus_next", "Down", show=False),
        Binding("k", "focus_previous", "Up", show=False),
    ]
    
    def __init__(self, categories, *args, **kwargs):
        """Initialize with available categories."""
        super().__init__(*args, **kwargs)
        self.categories = categories
    
    def compose(self) -> ComposeResult:
        """Create child widgets for the screen."""
        category_options = [("All", None)] + [(cat, cat) for cat in self.categories]
        status_options = [("All", None)] + [(status.value, status) for status in TaskStatus]
        
        yield Header()
        yield Container(
            Label("Search Tasks", id="title"),
            Select(category_options, id="category", prompt="Select category", value=None),
            Select(status_options, id="status", prompt="Select status", value=None),
            Horizontal(
                Button("Search", variant="success", id="search"),
                Button("Cancel", variant="default", id="cancel"),
                id="buttons"
            ),
            id="dialog"
        )
        yield Footer()
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press events."""
        if event.button.id == "search":
            category_select = self.query_one("#category", Select)
            status_select = self.query_one("#status", Select)
            
            # Get values, handling the case where nothing is selected
            category = category_select.value if category_select.value != Select.BLANK else None
            status = status_select.value if status_select.value != Select.BLANK else None
            
            self.dismiss({"category": category, "status": status})
        elif event.button.id == "cancel":
            self.action_cancel()
    
    def action_cancel(self) -> None:
        """Cancel and return to main screen."""
        self.dismiss(None)
    
    async def on_key(self, event) -> None:
        """Handle key events for custom j/k navigation in Select widgets."""
        if event.key in ("j", "k"):
            focused = self.focused
            if isinstance(focused, Select):
                # Simulate arrow keys for Select navigation
                from textual.events import Key
                if event.key == "j":
                    await focused._on_key(Key("down", "down"))
                elif event.key == "k":
                    await focused._on_key(Key("up", "up"))
                event.prevent_default()
                event.stop()


class TodoApp(App):
    """Main TUI application."""
    
    CSS = """
    #dialog {
        width: 60;
        height: auto;
        border: thick $background 80%;
        background: $surface;
        margin: 2 4;
        padding: 1 2;
    }
    
    #title {
        width: 100%;
        text-align: center;
        text-style: bold;
        margin-bottom: 1;
    }
    
    Input {
        margin: 1 0;
    }
    
    Select {
        margin: 1 0;
    }
    
    #buttons {
        width: 100%;
        height: auto;
        margin-top: 1;
        align: center middle;
    }
    
    Button {
        margin: 0 1;
    }
    
    DataTable {
        height: 100%;
    }
    """
    
    BINDINGS = [
        # Vim-style navigation
        Binding("j", "cursor_down", "Down", show=False),
        Binding("k", "cursor_up", "Up", show=False),
        Binding("g", "cursor_top", "Top", show=False),
        Binding("G", "cursor_bottom", "Bottom", show=False),
        Binding("ctrl+d", "page_down", "Page Down", show=False),
        Binding("ctrl+u", "page_up", "Page Up", show=False),
        # Task operations (vim-like)
        Binding("n", "new_task", "n:New"),
        Binding("a", "new_task", "New Task", show=False),
        Binding("o", "new_task", "New Task", show=False),
        Binding("e", "edit_task", "e:Edit"),
        Binding("d,d", "delete_task", "d:Delete", priority=True),
        Binding("x", "delete_task", "Delete", show=False),
        Binding("/", "search", "/:Search"),
        Binding("r", "refresh", "r:Refresh"),
        Binding(":", "command_mode", "Command", show=False),
        # Quit
        Binding("q", "quit", "q:Quit"),
        Binding("ctrl+c", "quit", "Quit", show=False),
    ]
    
    def __init__(self):
        """Initialize the application."""
        super().__init__()
        self.storage = TaskStorage()
        self.manager = TaskManager(self.storage)
    
    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Header()
        yield DataTable(id="tasks_table")
        yield Footer()
    
    def on_mount(self) -> None:
        """Set up the application on mount."""
        table = self.query_one("#tasks_table", DataTable)
        table.cursor_type = "row"
        table.add_columns("ID", "Description", "Category", "Status", "Created", "Result")
        self.refresh_table()
    
    def refresh_table(self, tasks=None) -> None:
        """Refresh the task table."""
        table = self.query_one("#tasks_table", DataTable)
        table.clear()
        
        if tasks is None:
            tasks = self.manager.get_all_tasks()
        
        for task in tasks:
            table.add_row(
                task.id[:8],
                task.description[:30],
                task.category,
                task.status.value,
                task.timestamp.strftime("%Y-%m-%d %H:%M"),
                task.result_comment[:20] if task.result_comment else ""
            )
    
    def action_new_task(self) -> None:
        """Create a new task."""
        try:
            # Check if we're on the main screen
            self.query_one("#tasks_table", DataTable)
        except:
            return
        
        def handle_result(result):
            if result:
                description, category = result
                self.manager.create_task(description, category)
                self.refresh_table()
                self.notify(f"Task created: {description}")
        
        self.push_screen(CreateTaskScreen(), handle_result)
    
    def action_edit_task(self) -> None:
        """Edit the selected task."""
        try:
            table = self.query_one("#tasks_table", DataTable)
        except:
            return
        if table.cursor_row is None or table.cursor_row >= len(self.manager.tasks):
            self.notify("No task selected", severity="warning")
            return
        
        task = self.manager.tasks[table.cursor_row]
        
        def handle_result(result):
            if result:
                self.manager.update_task(
                    task.id,
                    description=result["description"],
                    category=result["category"],
                    status=result["status"],
                    result_comment=result["result_comment"]
                )
                self.refresh_table()
                self.notify(f"Task updated: {result['description']}")
        
        self.push_screen(EditTaskScreen(task), handle_result)
    
    def action_delete_task(self) -> None:
        """Delete the selected task."""
        try:
            table = self.query_one("#tasks_table", DataTable)
        except:
            return
        if table.cursor_row is None or table.cursor_row >= len(self.manager.tasks):
            self.notify("No task selected", severity="warning")
            return
        
        task = self.manager.tasks[table.cursor_row]
        if self.manager.delete_task(task.id):
            self.refresh_table()
            self.notify(f"Task deleted: {task.description}")
    
    def action_search(self) -> None:
        """Search for tasks."""
        categories = self.manager.get_all_categories()
        
        def handle_result(result):
            if result:
                tasks = self.manager.search_tasks(
                    category=result["category"],
                    status=result["status"]
                )
                self.refresh_table(tasks)
                self.notify(f"Found {len(tasks)} task(s)")
        
        self.push_screen(SearchScreen(categories), handle_result)
    
    def action_refresh(self) -> None:
        """Refresh and show all tasks."""
        self.manager.tasks = self.storage.load_tasks()
        self.refresh_table()
        self.notify("Tasks refreshed")
    
    def action_cursor_down(self) -> None:
        """Move cursor down (vim j key)."""
        try:
            table = self.query_one("#tasks_table", DataTable)
            table.action_cursor_down()
        except:
            pass
    
    def action_cursor_up(self) -> None:
        """Move cursor up (vim k key)."""
        try:
            table = self.query_one("#tasks_table", DataTable)
            table.action_cursor_up()
        except:
            pass
    
    def action_cursor_top(self) -> None:
        """Move cursor to top (vim g key)."""
        try:
            table = self.query_one("#tasks_table", DataTable)
            if table.row_count > 0:
                table.cursor_row = 0
        except:
            pass
    
    def action_cursor_bottom(self) -> None:
        """Move cursor to bottom (vim G key)."""
        try:
            table = self.query_one("#tasks_table", DataTable)
            if table.row_count > 0:
                table.cursor_row = table.row_count - 1
        except:
            pass
    
    def action_page_down(self) -> None:
        """Move page down (vim Ctrl+d)."""
        try:
            table = self.query_one("#tasks_table", DataTable)
            table.action_page_down()
        except:
            pass
    
    def action_page_up(self) -> None:
        """Move page up (vim Ctrl+u)."""
        try:
            table = self.query_one("#tasks_table", DataTable)
            table.action_page_up()
        except:
            pass
    
    def action_command_mode(self) -> None:
        """Enter command mode (vim : key) - shows help."""
        self.notify("Commands: :q quit | :w save | :r refresh | :h help")


def main():
    """Run the application."""
    app = TodoApp()
    app.run()


if __name__ == "__main__":
    main()
