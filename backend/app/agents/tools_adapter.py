from typing import List, Dict, Any

def get_cohere_tools() -> List[Dict[str, Any]]:
    """Return the tool definitions for Cohere API."""
    return [
        {
            "name": "add_task",
            "description": "Create a new todo task.",
            "parameter_definitions": {
                "title": {"description": "The title of the task", "type": "str", "required": True},
                "description": {"description": "Detailed description of the task", "type": "str", "required": False},
                "due_date": {"description": "Due date in ISO 8601 format (YYYY-MM-DD)", "type": "str", "required": False}
            }
        },
        {
            "name": "list_tasks",
            "description": "List existing tasks, optionally filtered by status.",
            "parameter_definitions": {
                "status": {"description": "Filter by status: 'pending', 'completed', or 'all'. Defaults to 'pending'.", "type": "str", "required": False}
            }
        },
        {
            "name": "update_task",
            "description": "Update an existing task's details or status.",
            "parameter_definitions": {
                "task_id": {"description": "The unique ID of the task to update", "type": "str", "required": True},
                "title": {"description": "New title", "type": "str", "required": False},
                "description": {"description": "New description", "type": "str", "required": False},
                "due_date": {"description": "New due date (ISO 8601)", "type": "str", "required": False},
                "status": {"description": "New status ('pending' or 'completed')", "type": "str", "required": False}
            }
        },
        {
            "name": "complete_task",
            "description": "Mark a task as completed.",
            "parameter_definitions": {
                "task_id": {"description": "The unique ID of the task to complete", "type": "str", "required": True}
            }
        },
        {
            "name": "delete_task",
            "description": "Permanently delete a task.",
            "parameter_definitions": {
                "task_id": {"description": "The unique ID of the task to delete", "type": "str", "required": True}
            }
        },
        {
            "name": "get_current_user",
            "description": "Get information about the currently logged-in user (email, name).",
            "parameter_definitions": {}
        }
    ]
