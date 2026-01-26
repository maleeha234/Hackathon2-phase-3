import pytest
from unittest.mock import AsyncMock, MagicMock
from app.mcp.tools import add_task, list_tasks, update_task, delete_task, get_current_user
from app.models import Task, User

# Mock SQLModel select
from sqlmodel import select

@pytest.mark.asyncio
async def test_add_task():
    session = AsyncMock()
    user_id = "user123"

    result = await add_task(session, user_id, "Test Task", "Description")

    assert result["title"] == "Test Task"
    assert result["description"] == "Description"
    assert result["user_id"] == "user123"
    session.add.assert_called_once()
    session.commit.assert_awaited_once()
    session.refresh.assert_awaited_once()

@pytest.mark.asyncio
async def test_list_tasks():
    session = AsyncMock()
    user_id = "user123"

    # Mock result
    mock_task = Task(title="Test", user_id=user_id)
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = [mock_task]
    session.execute.return_value = mock_result

    result = await list_tasks(session, user_id)

    assert len(result) == 1
    assert result[0]["title"] == "Test"
    session.execute.assert_awaited_once()

@pytest.mark.asyncio
async def test_delete_task():
    session = AsyncMock()
    user_id = "user123"
    task_id = "task1"

    # Mock finding the task
    mock_task = Task(id=task_id, title="Test", user_id=user_id)
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_task
    session.execute.return_value = mock_result

    result = await delete_task(session, user_id, task_id)

    assert result["status"] == "success"
    session.delete.assert_awaited_once_with(mock_task)
    session.commit.assert_awaited_once()

@pytest.mark.asyncio
async def test_get_current_user():
    session = AsyncMock()
    user_id = "user123"

    # Mock finding user
    mock_user = User(id=user_id, email="test@example.com", name="Test User")
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_user
    session.execute.return_value = mock_result

    result = await get_current_user(session, user_id)

    assert result["email"] == "test@example.com"
