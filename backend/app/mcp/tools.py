from datetime import datetime
from typing import List, Optional, Dict, Any, Callable
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..models import Task, User

# --- Tool Implementations ---

async def add_task(session: AsyncSession, user_id: str, title: str, description: Optional[str] = None, due_date: Optional[str] = None) -> Dict[str, Any]:
    """Create a new task."""
    dt = None
    if due_date:
        try:
            # Handle ISO formats gracefully
            dt = datetime.fromisoformat(due_date.replace('Z', '+00:00'))
        except ValueError:
            return {"error": f"Invalid date format: {due_date}. Please use ISO 8601 (e.g., 2026-01-20)."}

    task = Task(title=title, description=description, due_date=dt, user_id=user_id)
    session.add(task)
    await session.commit()
    await session.refresh(task)
    return task.model_dump(mode='json')

async def list_tasks(session: AsyncSession, user_id: str, status: str = "pending") -> List[Dict[str, Any]]:
    """List tasks filtered by status (pending/completed/all)."""
    stmt = select(Task).where(Task.user_id == user_id)

    if status.lower() == "pending":
        stmt = stmt.where(Task.completed == False)
    elif status.lower() == "completed":
        stmt = stmt.where(Task.completed == True)

    # Sort by due date (nulls last) then created_at
    stmt = stmt.order_by(Task.due_date.asc().nulls_last(), Task.created_at.desc())

    result = await session.execute(stmt)
    tasks = result.scalars().all()
    return [t.model_dump(mode='json') for t in tasks]

async def update_task(session: AsyncSession, user_id: str, task_id: str, title: Optional[str] = None, description: Optional[str] = None, due_date: Optional[str] = None, status: Optional[str] = None) -> Dict[str, Any]:
    """Update an existing task."""
    stmt = select(Task).where(Task.id == task_id, Task.user_id == user_id)
    result = await session.execute(stmt)
    task = result.scalar_one_or_none()

    if not task:
        return {"error": f"Task not found (ID: {task_id})."}

    if title is not None:
        task.title = title
    if description is not None:
        task.description = description
    if due_date is not None:
        try:
            task.due_date = datetime.fromisoformat(due_date.replace('Z', '+00:00'))
        except ValueError:
             return {"error": f"Invalid date format: {due_date}."}
    if status is not None:
        if status.lower() == "completed":
            task.completed = True
        elif status.lower() == "pending":
            task.completed = False

    session.add(task)
    await session.commit()
    await session.refresh(task)
    return task.model_dump(mode='json')

async def complete_task(session: AsyncSession, user_id: str, task_id: str) -> Dict[str, Any]:
    """Mark a task as complete."""
    return await update_task(session, user_id, task_id, status="completed")

async def delete_task(session: AsyncSession, user_id: str, task_id: str) -> Dict[str, Any]:
    """Delete a task permanently."""
    stmt = select(Task).where(Task.id == task_id, Task.user_id == user_id)
    result = await session.execute(stmt)
    task = result.scalar_one_or_none()

    if not task:
        return {"error": f"Task not found (ID: {task_id})."}

    await session.delete(task)
    await session.commit()
    return {"status": "success", "message": f"Task {task_id} deleted."}

async def get_current_user(session: AsyncSession, user_id: str) -> Dict[str, Any]:
    """Get info about the current user."""
    stmt = select(User).where(User.id == user_id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        return {"error": "User not found."}

    return {"user_id": user.id, "email": user.email, "name": user.name}

# --- Tool Registry ---

TOOL_REGISTRY = {
    "add_task": add_task,
    "list_tasks": list_tasks,
    "update_task": update_task,
    "complete_task": complete_task,
    "delete_task": delete_task,
    "get_current_user": get_current_user
}
