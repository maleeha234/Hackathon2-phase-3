"""
Debug script to test the chat functionality step by step
"""
import asyncio
import sys
import os

# Add the backend directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from backend.app.agents.runner import AgentRunner
from backend.app.services.history_service import HistoryService
from backend.app.database import get_session
from backend.app.models import User
from sqlmodel import select


async def debug_chat():
    print("Starting chat debug...")

    # Create a test user if not exists
    async with get_session() as session:
        result = await session.execute(select(User).where(User.email == "debug@example.com"))
        user = result.scalar_one_or_none()

        if not user:
            user = User(id="debug_user_id", email="debug@example.com", name="Debug User")
            session.add(user)
            await session.commit()
            await session.refresh(user)

        user_id = user.id
        print(f"Using user_id: {user_id}")

    # Test the history service
    print("\nTesting history service...")
    async with get_session() as session:
        history_service = HistoryService(session)

        # Test getting or creating a conversation
        conversation = await history_service.get_or_create_conversation(user_id)
        print(f"Got conversation ID: {conversation.id}")

        # Test adding a message
        message = await history_service.add_message(conversation.id, "user", "Hello, can you help me?")
        print(f"Added message ID: {message.id if message.id else 'None'}")

        # Test getting history
        history = await history_service.get_history(conversation.id)
        print(f"Retrieved {len(history)} messages from history")

    # Test the agent runner
    print("\nTesting agent runner...")
    async with get_session() as session:
        runner = AgentRunner()

        # Test with a simple message
        chat_history = [{"role": "USER", "message": "Hello"}]

        try:
            print("Calling agent runner...")
            response = await runner.run(session, user_id, "Hello, can you help me?", chat_history)
            print(f"Agent response: {response}")
        except Exception as e:
            print(f"Error in agent runner: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(debug_chat())