"""
Test script to verify the complete chatbot functionality with authentication.
This script will:
1. Register a test user
2. Get an authentication token
3. Test the chat functionality
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_chatbot_flow():
    print("Testing complete chatbot flow...")

    # Step 1: Register a test user
    print("\n1. Creating test user...")
    signup_data = {
        "email": "test@example.com",
        "password": "TestPass123!",
        "name": "Test User"
    }

    response = requests.post(f"{BASE_URL}/api/auth/signup", json=signup_data)

    if response.status_code == 200:
        result = response.json()
        token = result.get("access_token", "")
        user_id = result.get("user", {}).get("id", "")
        print(f"SUCCESS: User created successfully")
        print(f"  User ID: {user_id}")
    else:
        # If user already exists, try to sign in
        print(f"INFO: User might already exist, trying to sign in...")
        signin_data = {
            "email": "test@example.com",
            "password": "TestPass123!"
        }
        response = requests.post(f"{BASE_URL}/api/auth/signin", json=signin_data)

        if response.status_code == 200:
            result = response.json()
            token = result.get("access_token", "")
            user_id = result.get("user", {}).get("id", "")
            print(f"SUCCESS: Signed in successfully")
            print(f"  User ID: {user_id}")
        else:
            print(f"ERROR: Failed to create/sign in user: {response.text}")
            return

    # Step 2: Test the chat functionality
    print(f"\n2. Testing chat functionality...")

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    # Test sending a message to the chat endpoint
    chat_data = {
        "message": "Hello, can you help me add a task?",
        "conversation_id": None
    }

    response = requests.post(f"{BASE_URL}/api/{user_id}/chat", headers=headers, json=chat_data)

    if response.status_code == 200:
        result = response.json()
        print(f"SUCCESS: Chat message sent successfully")
        print(f"  Conversation ID: {result.get('conversation_id')}")
        print(f"  Response: {result.get('response', '')[:100]}...")
    else:
        print(f"ERROR: Chat request failed: {response.text}")
        print(f"  Status code: {response.status_code}")

    # Step 3: Test adding a task via chat
    print(f"\n3. Testing task creation via chat...")

    chat_data = {
        "message": "Add a task to buy groceries",
        "conversation_id": result.get('conversation_id')
    }

    response = requests.post(f"{BASE_URL}/api/{user_id}/chat", headers=headers, json=chat_data)

    if response.status_code == 200:
        result = response.json()
        print(f"SUCCESS: Task creation request sent successfully")
        print(f"  Response: {result.get('response', '')[:100]}...")
    else:
        print(f"ERROR: Task creation request failed: {response.text}")

    print(f"\nFINISHED: Complete chatbot flow test finished!")

if __name__ == "__main__":
    test_chatbot_flow()