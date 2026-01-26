from datetime import datetime
from typing import Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from .conversation import Conversation

class Message(SQLModel, table=True):
    """Message model for individual chat turns."""

    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: int = Field(foreign_key="conversation.id", index=True)
    role: str = Field(max_length=20) # "user", "assistant", "system", "tool"
    content: str
    tool_calls: Optional[str] = Field(default=None) # JSON string
    tool_results: Optional[str] = Field(default=None) # JSON string
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    conversation: Optional["Conversation"] = Relationship(back_populates="messages")
