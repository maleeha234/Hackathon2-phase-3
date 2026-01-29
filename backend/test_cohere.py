import asyncio
import os
from backend.app.agents.cohere_client import CohereClient

async def test_cohere():
    client = CohereClient()
    print(f"Cohere client has API key: {client.has_api_key}")
    
    if client.has_api_key:
        try:
            print("Testing Cohere API call...")
            response = await client.client.chat(
                message="Hello, how are you?",
                model="command-r-08-2024"
            )
            print(f"Response: {response.text[:100]}...")
        except Exception as e:
            print(f"Error calling Cohere API: {e}")
    else:
        print("No API key found, using mock response")
        mock_response = client._CohereClient__init__.<locals>.MockCohereResponse("Hello")
        print(f"Mock response: {mock_response.text}")

if __name__ == "__main__":
    asyncio.run(test_cohere())