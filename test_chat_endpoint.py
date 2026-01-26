"""
Test script to check if the chat endpoint is working properly
"""
import requests
import json
import jwt

def test_chat_endpoint():
    # First, register a test user
    signup_data = {
        "email": "chat_test@example.com",
        "password": "Test1234",
        "name": "Chat Test User"
    }
    
    response = requests.post("http://localhost:8000/api/auth/signup", 
                            headers={"Content-Type": "application/json"},
                            data=json.dumps(signup_data))
    
    print(f"Signup response: {response.status_code}")
    if response.status_code == 200:
        token_data = response.json()
        access_token = token_data.get('access_token')
        user_id = token_data['user']['id']
        
        print(f"User ID: {user_id}")
        
        # Now test the chat endpoint
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {access_token}"
        }
        
        chat_data = {
            "message": "Hello, can you help me add a task?",
            "conversation_id": None
        }
        
        # The endpoint should be /api/{user_id}/chat
        chat_url = f"http://localhost:8000/api/{user_id}/chat"
        print(f"Chat URL: {chat_url}")
        
        response = requests.post(chat_url,
                                headers=headers,
                                data=json.dumps(chat_data))
        
        print(f"Chat response status: {response.status_code}")
        print(f"Chat response: {response.text}")
        
        if response.status_code == 200:
            print("SUCCESS: Chat endpoint is working!")
            response_data = response.json()
            print(f"Conversation ID: {response_data.get('conversation_id')}")
            print(f"Assistant message: {response_data.get('assistant_message')}")
        else:
            print("ERROR: Chat endpoint is not working properly")
    else:
        print(f"Signup failed: {response.text}")

if __name__ == "__main__":
    test_chat_endpoint()