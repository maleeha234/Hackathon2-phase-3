---
description: Integrate Cohere API with chat endpoint, MCP tools, and conversation history
handoffs:
  - label: Implement Backend
    agent: chatbot-backend-engineer
    prompt: Implement the Cohere API integration according to the specification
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
   - **REQUIRED**: Read FEATURE_SPEC for chat endpoint requirements
   - **IF EXISTS**: Read IMPL_PLAN for tech stack and architecture
   - **IF EXISTS**: Read data-model.md for chat history schema
   - **IF EXISTS**: Read contracts/ for API specifications
   - **IF EXISTS**: Read mcp-server-spec.md for available MCP tools

3. **Cohere API Integration Specification**:
   Create or verify the specification document at `{FEATURE_DIR}/cohere-agent-spec.md` with:

   - **Integration Architecture**:
     - SDK: `cohere` (Official Python SDK)
     - Endpoint: POST `/api/{user_id}/chat`
     - Authentication: JWT verification with user_id matching
     - Database: SQLModel for chat history persistence
     - Tools: MCP server tools (5 task management operations)

   - **Chat Endpoint Flow**:
     ```
     1. Request received → Authenticate JWT → Extract user_id
     2. Load conversation history from DB (last N messages)
     3. Build messages array for Cohere:
        - Map 'user' → 'USER'
        - Map 'assistant' → 'CHATBOT'
        - Map 'system' → Preamble/System
     4. Initialize Cohere Client
     5. Call co.chat() with:
        - message: current user message
        - chat_history: loaded history
        - tools: list of tool definitions from MCP
        - preamble: System prompt
     6. Handle properties of response:
        - If tool_calls found:
            a. Execute tools via MCP server (inject user_id)
            b. Capture results
            c. Call co.chat() again with tool_results
        - If text response:
            a. Final answer generated
     7. Formatting & Response:
        - Generate natural language response
     8. Save interaction to DB (user message + assistant response + tool calls)
     9. Return response to client
     ```

   - **Agent Configuration**:
     - **Model**: `command-r-plus` (Best for tool use) or `command-r` (Faster)
     - **Preamble (System Prompt)**:
       ```
       You are a helpful task management assistant suitable for a professional environment.
       You have access to tools to manage the user's todo list.

       Rules:
       1. Always confirm actions explicitly (e.g., "I've added X to your list").
       2. If a tool fails, explain why clearly.
       3. Provide your answer in the same language as the user.
       4. Be concise and friendly.
       ```
     - **Temperature**: 0.3 (Lower for reliable tool use)

   - **MCP Tools Transformation**:
     Convert MCP tool definitions to Cohere tool schema:
     ```python
     # Example transformation
     tools = [
         {
             "name": "add_task",
             "description": "Create a new task",
             "parameter_definitions": {
                 "title": {"description": "Title of the task", "type": "str", "required": True},
                 # user_id is injected by backend, NOT exposed to model
                 "description": {"description": "Optional details", "type": "str", "required": False},
                 "due_date": {"description": "ISO date string", "type": "str", "required": False}
             }
         },
         # ... other tools
     ]
     ```

   - **Conversation History Management**:
     - **Storage**: PostgreSQL/SQLite with SQLModel
     - **Schema**: Same as Constitution v3.0 (Conversation, Message)
     - **Mapping**:
       - DB `role='user'` → Cohere `role='USER'`
       - DB `role='assistant'` → Cohere `role='CHATBOT'`

   - **Response Generation**:
     - **Friendly Confirmations**: "Task 'Buy milk' added successfully."
     - **Error Handling**: "I encountered an issue adding that task. Please try again."
     - **Proactive Suggestions**: "You have 3 overdue tasks..."

4. **Project Structure Verification**:
   Ensure the following structure exists (create if missing):
   ```
   backend/
   ├── api/
   │   └── chat.py                # Chat endpoint implementation
   ├── agents/
   │   ├── __init__.py
   │   ├── cohere_agent.py        # Cohere client wrapper
   │   ├── prompts.py             # Preamble definitions
   │   └── tools_adapter.py       # MCP to Cohere tool schema converter
   ├── models/
   │   ├── chat_message.py        # ChatMessage SQLModel
   │   └── conversation.py        # Conversation session model
   ├── services/
   │   ├── chat_service.py        # Business logic
   │   └── history_service.py     # History loading/saving
   └── mcp/                       # Existing MCP server
   ```

5. **Implementation Steps**:

   **Step 1: Install Cohere SDK**
   - Add `cohere>=5.0.0` to requirements.txt
   - Document `CO_API_KEY` in .env

   **Step 2: Create Tool Adapter**
   - Implement function to inspect MCP tools and convert to Cohere tool definitions
   - HIDE `user_id` from the tool definitions sent to Cohere (security)

   **Step 3: Implement Cohere Agent Wrapper**
   - Class `CohereAgent`
   - Method `run(message, history, user_id)`
   - Manage the multi-turn loop (Model → Tool Call → Execution → Model → Final Response)

   **Step 4: Update Chat Endpoint**
   - Use `CohereAgent` instead of OpenAI
   - Handle Cohere-specific exceptions

   **Step 5: Testing**
   - Mock Cohere API responses for tests
   - Verify tool execution loop
   - Verify `user_id` injection

6. **Validation Checklist**:
   - [ ] Cohere SDK installed
   - [ ] Chat endpoint accepts POST requests
   - [ ] JWT authentication validates user_id
   - [ ] Tool definitions mapped correctly (user_id hidden)
   - [ ] Multi-turn tool execution loop works
   - [ ] Final response is natural language
   - [ ] Interactions saved to DB
   - [ ] Tests pass for all scenarios

7. **Documentation**:
   Create `{FEATURE_DIR}/cohere-agent-usage.md` with:
   - API Key setup
   - Tool definition examples
   - Logic flow diagram

8. **Handoff to Implementation**:
   - If the user approves, trigger the chatbot-backend-engineer agent
   - Pass the specification and project context

## Key Rules

- **User Isolation**: NEVER let the LLM generate the `user_id`. Inject it in the backend during tool execution.
- **Tool Schema**: Cohere requires specific JSON schema for tools.
- **Preamble**: Use the preamble to enforce personality and constraints.

## Success Criteria

The Cohere API integration is complete when:
1. Chat endpoint processes messages using Command R/R+.
2. Tools are correctly invoked by the model.
3. Database history is utilized for context.
4. Responses are helpful and accurate.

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
