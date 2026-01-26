---
description: Manage conversation persistence with create/load/save operations and async database handling
handoffs:
  - label: Implement Backend
    agent: chatbot-backend-engineer
    prompt: Implement the conversation persistence system according to the specification
    send: true
---

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Outline

1. **Prerequisites Check**: Run `.specify/scripts/powershell/check-prerequisites.ps1 -Json -RequireSpec -IncludePlan` from repo root and parse FEATURE_DIR, FEATURE_SPEC, IMPL_PLAN paths. All paths must be absolute.

2. **Load Context**:
   - **REQUIRED**: Read FEATURE_SPEC for conversation persistence requirements
   - **IF EXISTS**: Read IMPL_PLAN for database architecture
   - **IF EXISTS**: Read data-model.md for existing schema
   - **IF EXISTS**: Read openai-agent-spec.md for integration points

3. **Conversation Persistence Specification**:
   Create or verify the specification document at `{FEATURE_DIR}/conversation-persistence-spec.md` with:

   - **Database Schema**:
     ```python
     # Conversation Table
     class Conversation(SQLModel, table=True):
         __tablename__ = "conversations"

         id: Optional[int] = Field(default=None, primary_key=True)
         user_id: str = Field(index=True, nullable=False)
         name: Optional[str] = Field(default=None, max_length=255)
         created_at: datetime = Field(default_factory=datetime.utcnow)
         updated_at: datetime = Field(default_factory=datetime.utcnow)
         is_archived: bool = Field(default=False)

         # Relationships
         messages: List["Message"] = Relationship(back_populates="conversation")

         # Indexes
         __table_args__ = (
             Index('idx_user_conversations', 'user_id', 'created_at'),
             Index('idx_user_active', 'user_id', 'is_archived'),
         )

     # Message Table
     class Message(SQLModel, table=True):
         __tablename__ = "messages"

         id: Optional[int] = Field(default=None, primary_key=True)
         conversation_id: int = Field(foreign_key="conversations.id", index=True)
         role: str = Field(nullable=False)  # 'user', 'assistant', 'system', 'tool'
         content: str = Field(nullable=False)
         tool_calls: Optional[str] = Field(default=None)  # JSON string
         tool_results: Optional[str] = Field(default=None)  # JSON string
         created_at: datetime = Field(default_factory=datetime.utcnow)

         # Relationships
         conversation: Optional[Conversation] = Relationship(back_populates="messages")

         # Indexes
         __table_args__ = (
             Index('idx_conversation_messages', 'conversation_id', 'created_at'),
         )
     ```

   - **Core Operations**:

     **1. Create or Load Conversation**
     ```python
     async def get_or_create_conversation(
         user_id: str,
         conversation_id: Optional[int] = None,
         conversation_name: Optional[str] = None,
         db: AsyncSession = Depends(get_db)
     ) -> Conversation:
         """
         Load existing conversation by ID, or create new one by name.

         Logic:
         1. If conversation_id provided:
            - Load from DB where id = conversation_id AND user_id = user_id
            - Raise 404 if not found or user_id mismatch
         2. If conversation_name provided:
            - Try to load where user_id = user_id AND name = conversation_name
            - If not found, create new with that name
         3. If neither provided:
            - Create new conversation with auto-generated name (e.g., "Chat 2026-01-15")

         Returns: Conversation object
         """
     ```

     **2. Save User Message**
     ```python
     async def save_user_message(
         conversation_id: int,
         content: str,
         db: AsyncSession = Depends(get_db)
     ) -> Message:
         """
         Save user's message to the database.

         Steps:
         1. Create Message object with role='user'
         2. Link to conversation_id
         3. Set content
         4. Insert into DB
         5. Update conversation.updated_at
         6. Return Message object
         """
     ```

     **3. Save Assistant Response**
     ```python
     async def save_assistant_message(
         conversation_id: int,
         content: str,
         tool_calls: Optional[List[Dict]] = None,
         tool_results: Optional[List[Dict]] = None,
         db: AsyncSession = Depends(get_db)
     ) -> Message:
         """
         Save assistant's response with optional tool execution data.

         Steps:
         1. Create Message object with role='assistant'
         2. Link to conversation_id
         3. Set content (natural language response)
         4. Serialize tool_calls to JSON string if provided
         5. Serialize tool_results to JSON string if provided
         6. Insert into DB
         7. Update conversation.updated_at
         8. Return Message object
         """
     ```

     **4. Fetch Conversation History**
     ```python
     async def get_conversation_history(
         conversation_id: int,
         user_id: str,
         limit: int = 50,
         offset: int = 0,
         db: AsyncSession = Depends(get_db)
     ) -> List[Message]:
         """
         Fetch full message history for a conversation.

         Query:
         SELECT * FROM messages
         WHERE conversation_id = ?
         ORDER BY created_at ASC
         LIMIT ? OFFSET ?

         Security: Verify conversation belongs to user_id

         Returns: List of Message objects ordered chronologically
         """
     ```

     **5. List User Conversations**
     ```python
     async def list_user_conversations(
         user_id: str,
         include_archived: bool = False,
         limit: int = 20,
         offset: int = 0,
         db: AsyncSession = Depends(get_db)
     ) -> List[Conversation]:
         """
         List all conversations for a user.

         Query:
         SELECT * FROM conversations
         WHERE user_id = ?
         AND (is_archived = FALSE OR ?)
         ORDER BY updated_at DESC
         LIMIT ? OFFSET ?

         Returns: List of Conversation objects with message count
         """
     ```

     **6. Archive Conversation**
     ```python
     async def archive_conversation(
         conversation_id: int,
         user_id: str,
         db: AsyncSession = Depends(get_db)
     ) -> Conversation:
         """
         Soft delete by setting is_archived = True.

         Security: Verify conversation belongs to user_id
         """
     ```

     **7. Delete Conversation**
     ```python
     async def delete_conversation(
         conversation_id: int,
         user_id: str,
         db: AsyncSession = Depends(get_db)
     ) -> None:
         """
         Hard delete conversation and all messages (CASCADE).

         Security: Verify conversation belongs to user_id
         Warning: This is permanent!
         """
     ```

4. **Project Structure Verification**:
   Ensure the following structure exists (create if missing):
   ```
   backend/
   ├── models/
   │   ├── conversation.py        # Conversation SQLModel
   │   └── message.py             # Message SQLModel
   ├── services/
   │   ├── conversation_service.py  # Business logic
   │   └── message_service.py       # Message operations
   ├── repositories/
   │   ├── conversation_repo.py   # Data access layer
   │   └── message_repo.py        # Message queries
   ├── api/
   │   ├── conversations.py       # Conversation endpoints
   │   └── chat.py                # Chat endpoint (uses services)
   └── database.py                # Async session management
   ```

5. **Implementation Steps**:

   **Step 1: Database Models**
   - Create Conversation SQLModel with relationships
   - Create Message SQLModel with foreign key
   - Add indexes for performance
   - Setup cascade delete rules

   **Step 2: Async Database Configuration**
   ```python
   # database.py
   from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
   from sqlalchemy.orm import sessionmaker

   DATABASE_URL = "postgresql+asyncpg://user:pass@localhost/dbname"
   # or for SQLite: "sqlite+aiosqlite:///./database.db"

   engine = create_async_engine(DATABASE_URL, echo=True)
   async_session = sessionmaker(
       engine, class_=AsyncSession, expire_on_commit=False
   )

   async def get_db() -> AsyncSession:
       async with async_session() as session:
           yield session
   ```

   **Step 3: Repository Layer**
   Implement data access methods:
   - `create_conversation(user_id, name)`
   - `get_conversation_by_id(conversation_id, user_id)`
   - `get_conversation_by_name(user_id, name)`
   - `create_message(conversation_id, role, content, tool_calls, tool_results)`
   - `get_messages_by_conversation(conversation_id, limit, offset)`
   - `update_conversation_timestamp(conversation_id)`
   - `archive_conversation(conversation_id, user_id)`
   - `delete_conversation(conversation_id, user_id)`

   **Step 4: Service Layer**
   Implement business logic:
   - `get_or_create_conversation()` - handles ID vs name logic
   - `save_user_message()` - wraps repository + validation
   - `save_assistant_message()` - handles tool call serialization
   - `get_conversation_history()` - security check + fetch
   - `list_user_conversations()` - with pagination
   - `format_messages_for_agent()` - converts DB format to OpenAI format

   **Step 5: API Endpoints**
   ```python
   # GET /api/{user_id}/conversations
   # List all conversations for user

   # POST /api/{user_id}/conversations
   # Create new conversation with optional name

   # GET /api/{user_id}/conversations/{conversation_id}
   # Get conversation details with message count

   # GET /api/{user_id}/conversations/{conversation_id}/messages
   # Fetch full message history

   # DELETE /api/{user_id}/conversations/{conversation_id}
   # Archive or hard delete conversation

   # POST /api/{user_id}/chat
   # Send message (existing endpoint, now uses conversation service)
   ```

   **Step 6: Integration with Chat Endpoint**
   ```python
   # api/chat.py
   @router.post("/{user_id}/chat")
   async def chat(
       user_id: str,
       request: ChatRequest,  # {message, conversation_id?, conversation_name?}
       current_user: User = Depends(verify_jwt),
       db: AsyncSession = Depends(get_db)
   ):
       # 1. Verify user_id matches JWT
       if current_user.id != user_id:
           raise HTTPException(status_code=403)

       # 2. Get or create conversation
       conversation = await conversation_service.get_or_create_conversation(
           user_id=user_id,
           conversation_id=request.conversation_id,
           conversation_name=request.conversation_name,
           db=db
       )

       # 3. Save user message
       await message_service.save_user_message(
           conversation_id=conversation.id,
           content=request.message,
           db=db
       )

       # 4. Load conversation history
       history = await message_service.get_conversation_history(
           conversation_id=conversation.id,
           user_id=user_id,
           limit=50,
           db=db
       )

       # 5. Format messages for agent
       messages = await message_service.format_messages_for_agent(history)
       messages.append({"role": "user", "content": request.message})

       # 6. Run agent (existing logic)
       response = await openai_agent.run(messages, user_id)

       # 7. Save assistant response
       await message_service.save_assistant_message(
           conversation_id=conversation.id,
           content=response.content,
           tool_calls=response.tool_calls,
           tool_results=response.tool_results,
           db=db
       )

       # 8. Return response
       return {
           "conversation_id": conversation.id,
           "message": response.content,
           "tool_calls": response.tool_calls
       }
   ```

   **Step 7: Error Handling**
   - Conversation not found (404)
   - Unauthorized access (403) - user_id mismatch
   - Database connection errors (503)
   - Constraint violations (400)
   - Async operation timeouts

   **Step 8: Async Best Practices**
   ```python
   # Use async/await consistently
   async def save_message(...):
       async with db.begin():  # Transaction
           message = Message(...)
           db.add(message)
           await db.commit()
           await db.refresh(message)
           return message

   # Handle async exceptions
   try:
       result = await async_operation()
   except SQLAlchemyError as e:
       logger.error(f"Database error: {e}")
       raise HTTPException(status_code=500, detail="Database error")
   except asyncio.TimeoutError:
       logger.error("Operation timeout")
       raise HTTPException(status_code=504, detail="Request timeout")
   ```

   **Step 9: Testing**
   - Unit tests for services (mock repository)
   - Integration tests for repositories (test DB)
   - API endpoint tests (async test client)
   - Concurrent request handling tests
   - Transaction rollback tests

   **Step 10: Performance Optimization**
   - Add database indexes (done in schema)
   - Implement connection pooling
   - Use pagination for large histories
   - Cache recent conversations (optional Redis)
   - Lazy load relationships

6. **Validation Checklist**:
   - [ ] Conversation and Message models created with relationships
   - [ ] Async database session configured
   - [ ] Repository layer implements all CRUD operations
   - [ ] Service layer handles business logic
   - [ ] get_or_create_conversation works with ID/name/neither
   - [ ] User messages saved correctly
   - [ ] Assistant messages saved with tool data
   - [ ] History fetched ordered by created_at
   - [ ] User isolation enforced (user_id checks)
   - [ ] Cascade delete configured
   - [ ] API endpoints created and documented
   - [ ] Chat endpoint integrated with conversation service
   - [ ] Error handling covers all failure modes
   - [ ] Async operations use proper patterns
   - [ ] Tests pass for all scenarios
   - [ ] Performance indexes in place

7. **Example Usage Flow**:

   **Scenario 1: New Conversation**
   ```python
   # User sends first message
   POST /api/user123/chat
   {
     "message": "What tasks do I have?",
     "conversation_name": "Morning Planning"
   }

   # Backend:
   # 1. No conversation_id, but name provided
   # 2. Check if "Morning Planning" exists for user123 → No
   # 3. Create new Conversation(user_id="user123", name="Morning Planning")
   # 4. Save user message to conversation
   # 5. Run agent, get response
   # 6. Save assistant message
   # 7. Return response with conversation_id

   Response:
   {
     "conversation_id": 42,
     "message": "You have 3 pending tasks: ..."
   }
   ```

   **Scenario 2: Continue Existing Conversation**
   ```python
   # User continues conversation
   POST /api/user123/chat
   {
     "message": "Mark the first one as complete",
     "conversation_id": 42
   }

   # Backend:
   # 1. Load conversation 42, verify user_id
   # 2. Load message history (50 messages)
   # 3. Save new user message
   # 4. Format history for agent context
   # 5. Run agent with full context
   # 6. Save assistant response
   # 7. Return response
   ```

   **Scenario 3: List Conversations**
   ```python
   GET /api/user123/conversations

   Response:
   {
     "conversations": [
       {
         "id": 42,
         "name": "Morning Planning",
         "message_count": 8,
         "updated_at": "2026-01-15T10:30:00Z"
       },
       {
         "id": 41,
         "name": "Chat 2026-01-14",
         "message_count": 3,
         "updated_at": "2026-01-14T15:00:00Z"
       }
     ]
   }
   ```

8. **Advanced Features** (Optional):

   - **Conversation Titles**:
     - Auto-generate from first message
     - Allow user to rename
     - Update title field

   - **Message Search**:
     - Full-text search across messages
     - Filter by date range
     - Search within conversation

   - **Export Conversations**:
     - Export as JSON/CSV
     - Include timestamps and tool calls
     - Privacy compliance

   - **Conversation Sharing**:
     - Generate shareable links
     - Read-only access
     - Expiring tokens

   - **Message Reactions**:
     - Thumbs up/down on assistant messages
     - Use for model fine-tuning
     - Track helpful responses

9. **Documentation**:
   Create `{FEATURE_DIR}/conversation-persistence-usage.md` with:
   - Database schema diagram
   - API endpoint documentation
   - Example request/response flows
   - Async operation patterns
   - Error handling guide
   - Performance tuning tips

10. **Handoff to Implementation**:
    - If the user approves, trigger the chatbot-backend-engineer agent
    - Pass the specification and project context
    - Monitor implementation progress
    - Validate against the checklist above

## Key Rules

- **User Isolation**: Always verify user_id before accessing conversations
- **Async Consistency**: Use async/await throughout the stack
- **Transaction Safety**: Wrap multi-step operations in transactions
- **Cascade Deletes**: Configure properly to avoid orphaned messages
- **Performance**: Index user_id and conversation_id columns
- **History Limits**: Default to 50 messages, make configurable
- **Timestamp Updates**: Update conversation.updated_at on new messages

## Common Pitfalls to Avoid

- ❌ Mixing sync and async database operations
- ❌ Not verifying user_id before loading conversations
- ❌ Loading entire conversation history without pagination
- ❌ Forgetting to update conversation.updated_at
- ❌ Not handling cascade deletes properly
- ❌ Missing indexes on foreign keys
- ❌ Not serializing tool_calls/tool_results to JSON
- ❌ Blocking async operations with sync code

## Success Criteria

The conversation persistence system is complete when:
1. Conversations can be created by ID, name, or auto-generated
2. User and assistant messages save correctly
3. Full history loads ordered chronologically
4. User isolation is enforced everywhere
5. Async operations are performant and reliable
6. Chat endpoint integrates seamlessly
7. All CRUD operations work with proper error handling
8. Tests pass for all scenarios
9. Documentation is clear and complete
10. Performance is optimized with indexes

---

As the main request completes, you MUST create and complete a PHR (Prompt History Record) using agent‑native tools when possible.

1) Determine Stage
   - Stage: constitution | spec | plan | tasks | red | green | refactor | explainer | misc | general

2) Generate Title and Determine Routing:
   - Generate Title: 3–7 words (slug for filename)
   - Route is automatically determined by stage:
     - `constitution` → `history/prompts/constitution/`
     - Feature stages → `history/prompts/<feature-name>/` (spec, plan, tasks, red, green, refactor, explainer, misc)
     - `general` → `history/prompts/general/`

3) Create and Fill PHR (Shell first; fallback agent‑native)
   - Run: `.specify/scripts/bash/create-phr.sh --title "<title>" --stage <stage> [--feature <name>] --json`
   - Open the file and fill remaining placeholders (YAML + body), embedding full PROMPT_TEXT (verbatim) and concise RESPONSE_TEXT.
   - If the script fails:
     - Read `.specify/templates/phr-template.prompt.md` (or `templates/…`)
     - Allocate an ID; compute the output path based on stage from step 2; write the file
     - Fill placeholders and embed full PROMPT_TEXT and concise RESPONSE_TEXT

4) Validate + report
   - No unresolved placeholders; path under `history/prompts/` and matches stage; stage/title/date coherent; print ID + path + stage + title.
   - On failure: warn, don't block. Skip only for `/sp.phr`.
