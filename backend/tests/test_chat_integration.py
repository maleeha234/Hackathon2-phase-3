import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from httpx import AsyncClient, ASGITransport
from backend.app.main import app
from backend.app.database import get_session
from backend.app.auth import get_current_user

@pytest.fixture
def mock_agent_runner():
    with patch("backend.app.routers.chat.AgentRunner") as MockRunner:
        runner_instance = MockRunner.return_value
        runner_instance.run = AsyncMock(return_value="Hello! I can help you with your tasks.")
        yield runner_instance

@pytest.fixture
def mock_history_service():
    with patch("backend.app.routers.chat.HistoryService") as MockHistoryService:
        instance = MockHistoryService.return_value
        # Mock Conversation object
        conversation = MagicMock()
        conversation.id = 1
        instance.get_last_conversation = AsyncMock(return_value=conversation)

        # Mock Message objects
        msg = MagicMock()
        msg.role = "user"
        msg.content = "previous message"
        instance.get_history = AsyncMock(return_value=[msg])

        instance.add_message = AsyncMock()
        yield instance

@pytest.mark.asyncio
async def test_chat_endpoint(mock_agent_runner, mock_history_service):
    user_id = "test_user_123"
    app.dependency_overrides[get_current_user] = lambda: user_id

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post(
            f"/api/{user_id}/chat",
            json={"message": "Hi, who are you?"}
        )

    app.dependency_overrides = {}

    assert response.status_code == 200
    data = response.json()
    assert "response" in data
    assert data["response"] == "Hello! I can help you with your tasks."

    # Verify AgentRunner was called
    mock_agent_runner.run.assert_called_once()

    # Verify HistoryService interactions
    mock_history_service.get_last_conversation.assert_called_once_with(user_id)
    assert mock_history_service.add_message.call_count == 2

@pytest.mark.asyncio
async def test_chat_history_persistence(mock_history_service, mock_agent_runner):
    # Reuse the same logic but focus on verification
    user_id = "test_user_456"
    app.dependency_overrides[get_current_user] = lambda: user_id

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        await ac.post(
            f"/api/{user_id}/chat",
            json={"message": "Test message"}
        )

    app.dependency_overrides = {}

    # Verify history was retrieved
    mock_history_service.get_last_conversation.assert_called_once_with(user_id)

    # Verify messages were added (user message + agent response)
    assert mock_history_service.add_message.call_count == 2

    # Check first call (User message)
    first_call = mock_history_service.add_message.call_args_list[0]
    # Check args: conversation_id, role, content
    args, kwargs = first_call
    assert args[0] == 1 # conversation_id
    assert args[1] == "user"
    assert args[2] == "Test message"

    # Check second call (Assistant response)
    second_call = mock_history_service.add_message.call_args_list[1]
    args2, kwargs2 = second_call
    assert args2[0] == 1
    assert args2[1] == "assistant"
    assert args2[2] == "Hello! I can help you with your tasks."
