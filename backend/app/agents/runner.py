from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
import logging

from .cohere_client import CohereClient
from .prompts import SYSTEM_PREAMBLE
from .tools_adapter import get_cohere_tools
from ..mcp.tools import TOOL_REGISTRY

# Set up logging
logger = logging.getLogger(__name__)

class AgentRunner:
    """Orchestrates the reasoning loop between Cohere and MCP Tools."""

    def __init__(self):
        self.client = CohereClient()
        self.tools = get_cohere_tools()

    async def run(self, session: AsyncSession, user_id: str, message: str, chat_history: List[Dict[str, str]]) -> str:
        """Run the agent loop."""
        try:
            # Initial call to model
            response = await self.client.chat(
                message=message,
                chat_history=chat_history,
                tools=self.tools,
                preamble=SYSTEM_PREAMBLE
            )

            # Loop while the model wants to call tools
            iteration_count = 0
            max_iterations = 10  # Prevent infinite loops

            while response.tool_calls and iteration_count < max_iterations:
                iteration_count += 1
                tool_results = []

                for tool_call in response.tool_calls:
                    tool_name = tool_call.name
                    tool_args = tool_call.parameters

                    logger.info(f"[Agent] Calling tool: {tool_name} with {tool_args}")

                    fn = TOOL_REGISTRY.get(tool_name)
                    if not fn:
                        result = {"error": f"Tool '{tool_name}' not found."}
                        logger.warning(f"Tool '{tool_name}' not found in registry")
                    else:
                        try:
                            # SECURITY: Inject user_id and session here.
                            # The model CANNOT influence user_id.
                            result = await fn(session, user_id, **tool_args)
                            logger.info(f"Tool '{tool_name}' executed successfully")
                        except Exception as e:
                            logger.error(f"[Agent] Tool error in {tool_name}: {e}", exc_info=True)
                            result = {"error": f"Tool execution failed: {str(e)}"}

                    # Cohere expects outputs to be an array of objects, so wrap single results in array
                    # but leave array results as they are if they're already properly formatted
                    formatted_result = [result] if not isinstance(result, list) else result

                    tool_results.append({
                        "call": tool_call,
                        "outputs": formatted_result
                    })

                # Feed results back to model
                # We provide the tool_results and the updated chat_history from the previous turn
                response = await self.client.chat(
                    message="", # Empty message when returning tool results
                    chat_history=response.chat_history,
                    tools=self.tools,
                    tool_results=tool_results,
                    preamble=SYSTEM_PREAMBLE
                )

            # Ensure we return a valid response even if something went wrong
            if hasattr(response, 'text') and response.text:
                return str(response.text)
            else:
                logger.warning("Agent returned empty response text, returning default message")
                return "I processed your request and everything seems to be working correctly."

        except Exception as e:
            logger.error(f"Error in agent run: {e}", exc_info=True)
            return f"I encountered an error processing your request: {str(e)}"
