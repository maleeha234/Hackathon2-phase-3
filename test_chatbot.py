"""
Test script to verify the chatbot functionality.
This script tests the backend chat functionality with mocked responses when COHERE_API_KEY is not available.
"""
import asyncio
import sys
import os

# Add the backend directory to the path so we can import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from backend.app.agents.runner import AgentRunner
from backend.app.agents.cohere_client import CohereClient

async def test_chatbot():
    print("Testing chatbot functionality...")
    
    # Test the Cohere client directly
    client = CohereClient()
    
    print(f"Cohere API key configured: {client.has_api_key}")
    
    # Test a simple chat message
    chat_history = [{"role": "USER", "message": "Hello"}]
    
    try:
        response = await client.chat(
            message="Hi, how are you?",
            chat_history=chat_history,
            preamble="You are a helpful assistant."
        )
        
        print(f"Response text: {response.text}")
        print(f"Tool calls: {len(response.tool_calls) if hasattr(response, 'tool_calls') else 'N/A'}")
        
        # Test with tools
        tools = [
            {
                "name": "add_task",
                "description": "Create a new todo task.",
                "parameter_definitions": {
                    "title": {"description": "The title of the task", "type": "str", "required": True},
                    "description": {"description": "Detailed description of the task", "type": "str", "required": False}
                }
            }
        ]
        
        response_with_tools = await client.chat(
            message="Add a task to buy groceries",
            chat_history=chat_history,
            tools=tools,
            preamble="You are a helpful assistant."
        )
        
        print(f"Response with tools: {response_with_tools.text}")
        if hasattr(response_with_tools, 'tool_calls'):
            print(f"Tool calls detected: {[tc.name for tc in response_with_tools.tool_calls]}")
        
    except Exception as e:
        print(f"Error during chat test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_chatbot())