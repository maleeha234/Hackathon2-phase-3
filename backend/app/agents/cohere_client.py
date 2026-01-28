import os
from dotenv import load_dotenv
import cohere
from typing import List, Dict, Any, Optional
import logging

# Load environment variables from .env file
load_dotenv()

logger = logging.getLogger(__name__)

class CohereClient:
    """Wrapper for Cohere API interaction."""

    def __init__(self):
        self.api_key = os.getenv("COHERE_API_KEY")
        self.has_api_key = bool(self.api_key)

        if self.has_api_key:
            self.client = cohere.AsyncClient(self.api_key)
        else:
            self.client = None
            logger.warning("COHERE_API_KEY not set. Chatbot will use mock responses.")

        # Using a current Cohere model that should be available
        self.model = "command-r-08-2024"  # Using a specific version that should be available

    async def chat(
        self,
        message: str,
        chat_history: List[Dict[str, str]],
        tools: Optional[List[Dict[str, Any]]] = None,
        preamble: Optional[str] = None,
        tool_results: Optional[List[Dict[str, Any]]] = None
    ) -> Any:
        """Send chat request to Cohere."""
        try:
            if not self.has_api_key:
                # Return a mock response object when API key is not available
                logger.info("Using mock response due to missing API key")
                return MockCohereResponse(message, tools, tool_results)

            response = await self.client.chat(
                message=message,
                chat_history=chat_history,
                tools=tools,
                preamble=preamble,
                model=self.model,
                tool_results=tool_results
            )
            return response
        except Exception as e:
            logger.error(f"Cohere API error: {e}", exc_info=True)
            # Return a mock response in case of API failure
            return MockCohereResponse(message, tools, tool_results)

# Mock response class for when API key is not available
class MockCohereResponse:
    def __init__(self, message: str, tools: Optional[List[Dict[str, Any]]] = None, tool_results=None):
        self.text = self._generate_mock_response(message, tools, tool_results)
        # Only extract tool calls if there are no tool results to prevent infinite loops in the agent
        self.tool_calls = self._extract_tool_calls(message, tools) if tools and not tool_results else []
        self.chat_history = []  # Simplified for mock

    def _generate_mock_response(self, message: str, tools: Optional[List[Dict[str, Any]]], tool_results) -> str:
        # Simple mock responses based on the message content
        message_lower = message.lower()

        if tool_results:
            # If there are tool results, generate a response based on them
            return "I've processed your request using the tools."
        elif any(greeting in message_lower for greeting in ["hello", "hi", "hey", "good morning", "good afternoon", "good evening", "thanks", "thank you"]):
            return "Hello! I'm your AI task assistant. How can I help you manage your tasks today?"
        elif any(word in message_lower for word in ["add", "create", "new task"]):
            return "I can help you add a task. Please provide the task details."
        elif any(word in message_lower for word in ["list", "show", "view", "my tasks"]):
            return "I can help you view your tasks. Would you like to see pending or completed tasks?"
        elif any(word in message_lower for word in ["complete", "done", "finish"]):
            return "I can help you mark a task as complete. Please specify which task."
        elif any(word in message_lower for word in ["delete", "remove"]):
            return "I can help you list your tasks first so you can identify which one to delete. Here are your tasks: [sample task list with IDs]. Which one would you like to delete?"
        elif any(word in message_lower for word in ["update", "change", "modify"]):
            return "I can help you update a task. Please specify what you'd like to change."
        else:
            return f"I received your message: '{message}'. I'm an AI assistant that can help you manage your tasks. You can ask me to add, list, update, complete, or delete tasks."

    def _extract_tool_calls(self, message: str, tools: List[Dict[str, Any]]) -> list:
        # Simple extraction of potential tool calls from the message
        message_lower = message.lower()
        tool_calls = []

        for tool in tools:
            tool_name = tool.get("name", "")

            # Simple keyword matching to simulate tool calling
            if tool_name == "add_task" and any(word in message_lower for word in ["add", "create", "new task"]):
                # Extract potential title from message
                title = message.replace("add", "").replace("create", "").replace("task", "").strip()
                if title:
                    tool_calls.append(MockToolCall(tool_name, {"title": title}))
            elif tool_name == "list_tasks" and any(word in message_lower for word in ["list", "show", "view", "my tasks"]):
                tool_calls.append(MockToolCall(tool_name, {}))
            elif tool_name == "complete_task" and any(word in message_lower for word in ["complete", "done", "finish"]):
                # In a real scenario, we'd extract the task ID
                tool_calls.append(MockToolCall(tool_name, {"task_id": "mock_task_id"}))
            elif tool_name == "delete_task" and any(word in message_lower for word in ["delete", "remove"]):
                tool_calls.append(MockToolCall(tool_name, {"task_id": "mock_task_id"}))
            elif tool_name == "update_task" and any(word in message_lower for word in ["update", "change", "modify"]):
                tool_calls.append(MockToolCall(tool_name, {"task_id": "mock_task_id"}))

        return tool_calls

class MockToolCall:
    def __init__(self, name: str, parameters: dict):
        self.name = name
        self.parameters = parameters
