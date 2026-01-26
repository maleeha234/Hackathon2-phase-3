"""
Test the server startup and basic functionality
"""
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add the backend directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

def test_basic_functionality():
    print("Testing basic functionality...")
    
    # Test the cohere client with no API key
    from app.agents.cohere_client import CohereClient
    client = CohereClient()
    
    print(f"Has API key: {client.has_api_key}")
    print(f"Client initialized successfully: {client is not None}")
    
    # Test the mock response
    from app.agents.cohere_client import MockCohereResponse
    mock_resp = MockCohereResponse("Hello", [])
    print(f"Mock response text: {mock_resp.text}")
    print(f"Mock tool calls: {mock_resp.tool_calls}")
    
    # Test the agent runner
    from app.agents.runner import AgentRunner
    runner = AgentRunner()
    print(f"Runner initialized successfully: {runner is not None}")
    
    # Test the history service
    from app.services.history_service import HistoryService
    print(f"HistoryService class exists: {HistoryService is not None}")
    
    # Test the chat router functions
    from app.routers.chat import ChatRequest, ChatResponse
    req = ChatRequest(message="Hello", conversation_id=None)
    resp = ChatResponse(conversation_id=1, response="Hi there")
    print(f"Chat request/response models work: {req.message}, {resp.response}")

if __name__ == "__main__":
    test_basic_functionality()
    print("\nBasic functionality test completed successfully!")