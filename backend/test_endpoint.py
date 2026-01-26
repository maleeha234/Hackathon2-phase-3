"""
Direct test of the chat endpoint function
"""
import asyncio
from unittest.mock import AsyncMock, MagicMock
import sys
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add the backend directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

async def test_chat_endpoint_directly():
    print("Testing chat endpoint function directly...")
    
    # Create mock session
    mock_session = AsyncMock()
    
    # Create mock current user
    current_user_id = "test_user_123"
    
    # Import the chat function
    from app.routers.chat import chat, ChatRequest
    
    # Create a test request
    request = ChatRequest(message="Hello, how are you?", conversation_id=None)
    
    try:
        # Call the chat function directly
        result = await chat(
            user_id="test_user_123",
            request=request,
            current_user_id=current_user_id,
            session=mock_session
        )
        
        print(f"Success! Result: {result}")
        print(f"Conversation ID: {result.conversation_id}")
        print(f"Response: {result.response}")
        
    except Exception as e:
        print(f"Error occurred: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_chat_endpoint_directly())