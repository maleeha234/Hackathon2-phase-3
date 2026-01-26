from typing import List, Optional
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from ..models import Conversation, Message

class HistoryService:
    """Service for managing chat history and sessions."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_or_create_conversation(self, user_id: str, conversation_id: Optional[int] = None) -> Conversation:
        """Get existing conversation or create a new one."""
        if conversation_id:
            # Validate ownership
            statement = select(Conversation).where(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
            result = await self.session.execute(statement)
            conversation = result.scalar_one_or_none()
            if conversation:
                return conversation

        # Create new if not found or not provided
        new_conv = Conversation(user_id=user_id)
        self.session.add(new_conv)
        await self.session.commit()
        await self.session.refresh(new_conv)

        # Ensure the conversation has an ID
        if not new_conv.id:
            # If refresh didn't populate the ID, query it explicitly
            statement = select(Conversation).where(
                Conversation.user_id == user_id
            ).order_by(Conversation.created_at.desc()).limit(1)
            result = await self.session.execute(statement)
            new_conv = result.scalar_one_or_none()

        return new_conv

    async def get_last_conversation(self, user_id: str) -> Conversation:
        """Get the most recent conversation for a user, or create one."""
        statement = select(Conversation).where(
            Conversation.user_id == user_id
        ).order_by(Conversation.created_at.desc()).limit(1)

        result = await self.session.execute(statement)
        conversation = result.scalar_one_or_none()

        if conversation:
            return conversation

        return await self.get_or_create_conversation(user_id)

    async def add_message(
        self,
        conversation_id: int,
        role: str,
        content: str,
        tool_calls: Optional[str] = None,
        tool_results: Optional[str] = None
    ) -> Message:
        """Add a message to the conversation history."""
        msg = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            tool_calls=tool_calls,
            tool_results=tool_results
        )
        self.session.add(msg)
        await self.session.commit()
        await self.session.refresh(msg)
        return msg

    async def get_history(self, conversation_id: int, limit: int = 20) -> List[Message]:
        """Get the most recent messages for context."""
        # Get last N messages in chronological order (oldest -> newest) for the LLM
        statement = select(Message).where(
            Message.conversation_id == conversation_id
        ).order_by(Message.created_at.asc())

        result = await self.session.execute(statement)
        messages = result.scalars().all()

        # Limit the number of messages returned if needed
        if len(messages) > limit:
            messages = messages[-limit:]  # Take the last 'limit' messages

        return messages

    async def get_conversation_with_messages(self, conversation_id: int) -> Conversation:
        """Get a conversation with its messages eagerly loaded."""
        # Load conversation and messages in one query to avoid lazy loading
        conversation_statement = select(Conversation).where(
            Conversation.id == conversation_id
        )
        conversation_result = await self.session.execute(conversation_statement)
        conversation = conversation_result.scalar_one_or_none()

        if conversation:
            # Load messages separately to avoid lazy loading issues
            message_statement = select(Message).where(
                Message.conversation_id == conversation_id
            ).order_by(Message.created_at.asc())
            message_result = await self.session.execute(message_statement)
            messages = message_result.scalars().all()

            # Assign messages directly to avoid relationship lazy loading
            conversation.messages = messages

        return conversation
