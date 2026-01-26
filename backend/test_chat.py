"""
Test script to verify the chat functionality works correctly.
"""
import asyncio
import aiohttp
import json
from datetime import datetime, timedelta
from jose import jwt
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Create a test token
def create_test_token(user_id: str = "test_user_123"):
    """Create a test JWT token for authentication."""
    # Use the actual secret from the .env file
    secret = os.getenv("BETTER_AUTH_SECRET", "test_secret_for_testing_purposes_only")
    payload = {
        "sub": user_id,
        "exp": int((datetime.now() + timedelta(hours=1)).timestamp()),  # Use timestamp for proper encoding
        "iat": int(datetime.now().timestamp()),
    }
    token = jwt.encode(payload, secret, algorithm="HS256")
    return token

async def test_chat():
    """Test the chat endpoint to ensure it returns responses."""
    base_url = "http://localhost:8000/api"

    # Create a test user ID and token
    user_id = "test_user_123"
    token = create_test_token(user_id)

    # Test chat message
    chat_data = {
        "message": "Hello, how are you?",
        "conversation_id": None  # Will create a new conversation
    }

    url = f"{base_url}/{user_id}/chat"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }

    print(f"Testing chat endpoint: {url}")
    print(f"Sending message: {chat_data['message']}")

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=chat_data, headers=headers) as response:
                result = await response.json()
                print(f"Status: {response.status}")
                print(f"Response: {json.dumps(result, indent=2)}")

                if response.status == 200:
                    print("\nSUCCESS: Chat endpoint returned a response!")
                    print(f"Conversation ID: {result.get('conversation_id')}")
                    print(f"AI Response: {result.get('response')}")

                    # Test with the same conversation ID to continue the conversation
                    print("\n--- Testing continuation in same conversation ---")
                    chat_data_continued = {
                        "message": "What did I just say?",
                        "conversation_id": result.get('conversation_id')
                    }

                    async with session.post(url, json=chat_data_continued, headers=headers) as response2:
                        result2 = await response2.json()
                        print(f"Continuation Status: {response2.status}")
                        print(f"Continuation Response: {json.dumps(result2, indent=2)}")

                        if response2.status == 200:
                            print("\nSUCCESS: Conversation continuation works!")
                        else:
                            print(f"\nERROR: Continuation failed with status {response2.status}")
                else:
                    print(f"\nERROR: Chat endpoint failed with status {response.status}")
                    print(f"Error details: {result}")

    except Exception as e:
        print(f"\nERROR: Failed to connect to server: {e}")
        print("Make sure the backend server is running on http://localhost:8000")

if __name__ == "__main__":
    print("Testing chat functionality...")
    asyncio.run(test_chat())