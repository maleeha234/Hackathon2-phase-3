"""
Debug script to test imports and identify the issue
"""
import sys
import traceback

try:
    print("Testing imports...")

    # Test importing the main app
    from app.main import app
    print("[OK] Successfully imported app.main")

    # Test importing the chat router
    from app.routers.chat import chat
    print("[OK] Successfully imported chat router")

    # Test importing the history service
    from app.services.history_service import HistoryService
    print("[OK] Successfully imported history service")

    # Test importing the agent runner
    from app.agents.runner import AgentRunner
    print("[OK] Successfully imported agent runner")

    # Test importing the cohere client
    from app.agents.cohere_client import CohereClient
    print("[OK] Successfully imported cohere client")

    # Test importing models
    from app.models import User, Task, Conversation, Message
    print("[OK] Successfully imported models")

    # Test importing database
    from app.database import get_session, engine
    print("[OK] Successfully imported database components")

    print("\nAll imports successful! The issue might be elsewhere.")

except Exception as e:
    print(f"[ERROR] Import error: {e}")
    print("Full traceback:")
    traceback.print_exc()
    sys.exit(1)

# Now test the database initialization
try:
    print("\nTesting database initialization...")
    from app.database import init_db
    import asyncio

    async def test_db():
        await init_db()
        print("[OK] Database initialization successful")

    asyncio.run(test_db())

except Exception as e:
    print(f"[ERROR] Database error: {e}")
    print("Full traceback:")
    traceback.print_exc()
    sys.exit(1)

print("\nAll tests passed! The issue might be runtime-specific.")