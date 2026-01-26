"""
Simple test to check server response directly
"""
import requests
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

def test_server():
    # Create a test user ID and token
    user_id = "test_user_123"
    token = create_test_token(user_id)
    
    # Test chat message
    chat_data = {
        "message": "Hello, how are you?",
        "conversation_id": None  # Will create a new conversation
    }
    
    url = f"http://localhost:8000/api/{user_id}/chat"
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }
    
    print(f"Testing chat endpoint: {url}")
    print(f"Headers: {headers}")
    print(f"Data: {chat_data}")
    
    try:
        response = requests.post(url, json=chat_data, headers=headers)
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {response.headers}")
        print(f"Response Text: {response.text}")
        
        if response.status_code == 200:
            try:
                result = response.json()
                print(f"JSON Response: {json.dumps(result, indent=2)}")
                print("\nSUCCESS: Server responded with valid JSON!")
            except:
                print("\nERROR: Response is not valid JSON")
        else:
            print(f"\nERROR: Server returned status {response.status_code}")
            
    except Exception as e:
        print(f"ERROR connecting to server: {e}")

if __name__ == "__main__":
    test_server()