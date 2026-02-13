# PaToDo - Python Task Todo Manager

A beautiful terminal-based user interface (TUI) application for managing todo tasks, built with Python and Textual.

## Features

- ✅ **Create Tasks**: Add new tasks with description, category, and automatic timestamp
- ✏️ **Edit Tasks**: Update task details, change status, and add result comments
- 🗑️ **Delete Tasks**: Remove completed or unwanted tasks
- 🔍 **Search**: Filter tasks by category and/or status
- 📊 **Status Tracking**: Track tasks through four states: todo, in-progress, done, cancelled
- 💬 **Result Comments**: Add optional comments to completed tasks
- 💾 **Persistent Storage**: Tasks are saved to a JSON file automatically

## Requirements

- Python 3.8 or higher
- textual 0.47.1
- pytest 9.0.2 (for running tests)
- pytest-asyncio 1.3.0 (for async tests)
- pytest-cov 7.0.0 (for coverage reports)

## Installation

1. Clone or download this repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Running the Application

Start the application with:

```bash
python main.py
```

### Keyboard Shortcuts

The application uses vim-style keybindings for navigation and actions:

#### Navigation (Vim-style)
| Key | Action |
|-----|--------|
| `j` | Move down |
| `k` | Move up |
| `g` | Go to top |
| `G` | Go to bottom |
| `Ctrl+d` | Page down |
| `Ctrl+u` | Page up |

#### Task Operations
| Key | Action |
|-----|--------|
| `n`, `a`, `o` | Create a new task (new/insert mode) |
| `e` | Edit the selected task |
| `d` | Delete the selected task |
| `x` | Delete the selected task (alternative) |
| `/` | Search/filter tasks (j/k navigation works in search dialog) |
| `r` | Refresh and show all tasks |
| `:` | Command mode (shows help) |
| `q` | Quit the application |
| `Ctrl+c` | Quit the application |
| `Esc` | Cancel current dialog |

### Creating a Task

1. Press `n`, `a`, or `o` to open the new task dialog
2. Enter a description for your task
3. Enter a category (e.g., "work", "personal", "shopping")
4. Press the "Create" button or `Enter`

### Editing a Task

1. Navigate to the task you want to delete using `j`/`k`
2. Press `e` to open the edit dialog
3. Modify the description, category, or status
4. For tasks marked as "done", you can add a result comment
5. Press "Update" to save changes

### Deleting a Task

1. Navigate to the task you want to delete using `j`/`k`
2. Press `d` twice quickly (like vim delete line) or `x` to delete it
3. The task will be removed immediately

### Searching Tasks

1. Press `/` to open the search dialog (vim search)
2. Both category and status default to "All" (search all tasks)
3. Use `j`/`k` to navigate between and within the category and status select dropdowns
4. Select a specific category or status to filter, or leave as "All"
5. Press "Search" to apply filters
6. Press `r` to return to viewing all tasks

## Task Structure

Each task contains:

- **ID**: Unique identifier (auto-generated)
- **Description**: What needs to be done
- **Category**: Task category for organization
- **Status**: Current state (todo, in-progress, done, cancelled)
- **Timestamp**: When the task was created
- **Result Comment**: Optional comment for completed tasks

## Data Storage

Tasks are stored in a `tasks.json` file in the same directory as the application. The file is created automatically on first run and updated whenever tasks are modified.

## Running Tests

The application includes comprehensive unit tests with excellent coverage:
- **main.py**: 77% coverage
- **models.py**: 100% coverage  
- **storage.py**: 98% coverage
- **69 total tests** covering backend logic, data models, and TUI functionality

To run tests:

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run only backend tests
pytest test_todo.py

# Run only TUI tests
pytest test_main.py

# Run with coverage report
pytest --cov=. --cov-report=html
# Then open htmlcov/index.html in your browser
```

## Project Structure

```
patodo_py/
├── main.py          # TUI application and screens
├── models.py        # Data models (Task, TaskStatus)
├── storage.py       # Storage and task management logic
├── test_todo.py     # Unit tests for backend
├── test_main.py     # Integration tests for TUI
├── requirements.txt # Python dependencies
├── README.md        # This file
└── tasks.json       # Task storage (created automatically)
```
## Architecture

The application follows a clean architecture pattern with isolated test storage:

- **models.py**: Defines the data structures using dataclasses
- **storage.py**: Handles persistence and business logic
- **main.py**: Implements the TUI using Textual framework
- **Test isolation**: Tests use temporary storage files to avoid polluting production data

This separation makes the code maintainable, testable, and easy to extend.

## Examples

### Example Workflow

1. Start the app: `python main.py`
2. Create a task: Press `n`, enter "Write documentation" and category "work"
3. Navigate: Use `j`/`k` to move, `g`/`G` for top/bottom
4. Start working: Press `e`, change status to "in-progress"
5. Complete it: Press `e`, change status to "done", add result "Documentation completed"
6. Search: Press `/`, use `j`/`k` to navigate, filter by category "work" and status "done"
7. Delete: Navigate with `j`/`k` and press `d` twice to delete

## Troubleshooting

**Issue**: Application doesn't start
**Issue**: Tasks aren't saved
- **Solution**: Check that you have write permissions in the application directory

**Issue**: Display looks broken
- **Solution**: Make sure your terminal supports Unicode and has sufficient size (at least 80x24)

**Issue**: Tests are modifying my production data
- **Solution**: Tests now use isolated temporary storage files and won't affect your `tasks.json`

## License

This project is open source and available for educational and personal use.

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.
