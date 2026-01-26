"""Chat router module."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession as SASession
from pydantic import BaseModel
from typing import List, Dict, Optional
import logging

from ..auth import get_current_user
from ..database import get_session
from ..agents.runner import AgentRunner
from ..services.history_service import HistoryService
from ..models import Message

# Set up logging
logger = logging.getLogger(__name__)

router = APIRouter(tags=["chat"])

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[int] = None

class ChatResponse(BaseModel):
    conversation_id: int
    response: str  # Changed from assistant_message to response to match frontend expectations

@router.post("/{user_id}/chat", response_model=ChatResponse)
async def chat(
    user_id: str,
    request: ChatRequest,
    current_user_id: str = Depends(get_current_user),
    session: SASession = Depends(get_session),
):
    """Chat with the AI agent."""
    # Ensure legitimate access (user can only access their own chat)
    if user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this chat"
        )

    history_service = HistoryService(session)

    try:
        # Get or create conversation based on provided conversation_id or create a new one
        conversation = await history_service.get_or_create_conversation(user_id, request.conversation_id)

        # Ensure conversation.id is available before proceeding
        if not conversation.id:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to get conversation ID"
            )

        # 1. Save user message
        user_message = await history_service.add_message(conversation.id, "user", request.message)

        # 2. Get history (explicitly fetch all messages for the conversation)
        messages: List[Message] = await history_service.get_history(conversation.id)

        # Convert messages to the format expected by the LLM
        chat_history: List[Dict[str, str]] = []
        for msg in messages:
            # Skip the message we just added (the user's message)
            if msg.id != user_message.id:
                role = "USER" if msg.role == "user" else "CHATBOT"
                chat_history.append({"role": role, "message": msg.content})

        # 3. Run agent
        runner = AgentRunner()

        logger.info(f"Calling agent with message: {request.message[:50]}...")
        agent_response_text = await runner.run(session, user_id, request.message, chat_history)

        if not agent_response_text:
            logger.warning("Agent returned empty response")
            agent_response_text = "I processed your request but couldn't generate a response. Please try again."

        # 4. Save agent response
        await history_service.add_message(conversation.id, "assistant", agent_response_text)

        logger.info(f"Returning response: {agent_response_text[:50]}...")
        return ChatResponse(conversation_id=conversation.id, response=agent_response_text)

    except Exception as e:
        logger.error(f"Chat error: {str(e)}", exc_info=True)
        # Return a fallback error message - ensure we have a valid conversation_id
        try:
            conversation_id = conversation.id if 'conversation' in locals() and conversation.id else (request.conversation_id or -1)
        except:
            conversation_id = request.conversation_id or -1

        error_msg = "Sorry, I encountered an error processing your request. Please try again."
        return ChatResponse(conversation_id=conversation_id, response=error_msg)
