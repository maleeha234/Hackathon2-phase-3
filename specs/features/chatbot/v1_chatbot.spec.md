---
title: AI Todo Chatbot - Phase III Feature Specification
version: 1.0
date: 2026-01-16
status: APPROVED
author: Claude Code (Spec-Writer Agent)
target_audience: Hackathon Judges, Developers, AI Agents
---

# AI Todo Chatbot Integration

## 1. Vision & User Experience

The Phase III AI Chatbot is not just a feature; it is the evolution of the Todo application into an intelligent productivity partner. It transforms the static "list management" experience into a dynamic, conversational workflow.

**The "Magic" Experience:**
- **Natural**: Users speak their mind ("I need to finish the deck by Friday"). The AI understands intent, context, and time.
- **Proactive**: It confirms actions with confidence ("Got it. Added 'Finish deck' due this Friday.").
- **Aware**: It knows who you are ("You are logged in as user@example.com") and what you have on your plate.
- **Beautiful**: The interface is a stunning, glassmorphic panel that floats elegantly over the application, feeling like a premium layer of intelligence.

## 2. Architecture & Technology Stack

### Core Principles
1.  **Stateless Backend**: The server holds no conversation state in memory. Every request reconstructs context from the database.
2.  **Cohere-Powered Intelligence**: We replace OpenAI with **Cohere's Command R/R+ models** via the official `cohere` SDK, utilizing their advanced RAG/Tool Use capabilities.
3.  **MCP-Style Tooling**: A standardized set of tools (Model Context Protocol style) defines the boundaries of AI action.
4.  **Secure by Design**: User isolation is enforced at the API gateway foundation via JWT parsing.

### Stack Details
-   **AI**: Cohere API (`co.chat` endpoint)
-   **Backend**: FastAPI (Python 3.10+, Async)
-   **Database**: Neon PostgreSQL + SQLModel (AsyncSession)
-   **Auth**: Better Auth (JWT)
-   **Frontend**: Next.js 14, React 18, Tailwind CSS, Framer Motion (for animations)

## 3. Cohere API Adaptation Strategy

The system adapts "Agent" behavior using Cohere's native tool-calling capabilities.

**Flow:**
1.  **Request**: User sends message to `POST /api/{user_id}/chat`.
2.  **Context Loading**: Backend loads last N messages from `Message` table.
3.  **Prompt Construction**:
    -   **Preamble**: "You are a helpful assistant..."
    -   **Chat History**: Mapped from DB roles (user/assistant) to Cohere roles (USER/CHATBOT).
    -   **Tools**: List of JSON schema definitions passed to `co.chat`.
4.  **Reasoning Loop**:
    -   Call `co.chat(..., tools=tool_definitions)`.
    -   **If Tool Calls**: Cohere returns `tool_calls` list.
        -   Backend executes mapped Python functions (injecting `user_id` safely).
        -   Tool results are captured.
        -   Call `co.chat` again with `tool_results` to generate final response.
    -   **If Text**: Cohere returns natural language answer.
5.  **Response**: Final text returned to frontend; interaction saved to DB.

## 4. MCP-Style Tools Specification

The AI has access to **6 Tools**. All tools MUST accept `user_id` as a parameter (injected by backend), but this parameter is H HIDDEN from the model's tool definition to prevent hallucinated IDs.

### 4.1 `add_task`
-   **Purpose**: Create a new todo item.
-   **Parameters (Exposed to Model)**:
    -   `title` (str, required): The task name.
    -   `description` (str, optional): Additional details.
    -   `due_date` (str, optional): ISO 8601 date (e.g., "2026-01-20").
-   **Parameters (Hidden/Injected)**: `user_id`.
-   **Returns**: JSON object of created task.

### 4.2 `list_tasks`
-   **Purpose**: Retrieve current tasks.
-   **Parameters (Exposed to Model)**:
    -   `status` (str, optional): "pending", "completed", or "all". Default "pending".
-   **Parameters (Hidden/Injected)**: `user_id`.
-   **Returns**: JSON list of tasks.

### 4.3 `update_task`
-   **Purpose**: Modify an existing task.
-   **Parameters (Exposed to Model)**:
    -   `task_id` (int, required): The unique ID of the task.
    -   `title` (str, optional).
    -   `description` (str, optional).
    -   `due_date` (str, optional).
    -   `status` (str, optional): "pending" or "completed".
-   **Parameters (Hidden/Injected)**: `user_id`.
-   **Returns**: JSON of updated task.

### 4.4 `complete_task`
-   **Purpose**: specific shorthand for marking as done.
-   **Parameters (Exposed to Model)**:
    -   `task_id` (int, required).
-   **Parameters (Hidden/Injected)**: `user_id`.
-   **Returns**: JSON of updated task.

### 4.5 `delete_task`
-   **Purpose**: Permanently remove a task.
-   **Parameters (Exposed to Model)**:
    -   `task_id` (int, required).
-   **Parameters (Hidden/Injected)**: `user_id`.
-   **Returns**: `{"status": "success", "task_id": 123}`.

### 4.6 `get_current_user` (Bonus)
-   **Purpose**: Identify the current user context.
-   **Parameters (Exposed to Model)**: None.
-   **Parameters (Hidden/Injected)**: `user_id`.
-   **Returns**: `{"user_id": "...", "email": "user@example.com"}`.

## 5. Database Extensions

### `Conversation` Model
Allows multiple chat sessions per user (future-proofing), though v1 defaults to a single active conversation.

```python
class Conversation(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True)
    title: str = Field(default="New Chat")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

### `Message` Model
Stores the immutable history of interaction.

```python
class Message(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: int = Field(foreign_key="conversation.id", index=True)
    role: str # "user", "assistant", "system", "tool"
    content: str # content or tool_call_id
    tool_calls: Optional[str] # JSON string of tool calls
    tool_results: Optional[str] # JSON string of tool results
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

## 6. Backend API Endpoint

### `POST /api/{user_id}/chat`

**Authentication**: Header `Authorization: Bearer <token>`
**Validation**: URL `user_id` MUST match Token `sub`.

**Request Body**:
```json
{
  "message": "Add buy milk to my list",
  "conversation_id": 123 // Optional, creates new if missing
}
```

**Response**:
```json
{
  "conversation_id": 123,
  "message": "I've added 'Buy milk' to your pending tasks.",
  "tool_calls": [ ... ] // For frontend debug visualization
}
```

## 7. Frontend Chatbot UI Integration

### 7.1 Floating Trigger Button
-   **Position**: Fixed bottom-right (24px padding).
-   **Design**: Circular (60x60px), Emerald-500 gradient, drop-shadow-lg.
-   **Icon**: Chat bubble icon (SVG).
-   **Interaction**: Hover scale effect (1.05x). Pulse animation when idle to attract attention.

### 7.2 Chat Panel
-   **State**: Hidden by default. Slides up/in on toggle.
-   **Size**: 380px wide, 600px max-height (desktop). Full screen minus header on mobile.
-   **Style**:
    -   Backdrop: Glassmorphism (`backdrop-blur-md`, `bg-white/90` dark: `bg-slate-900/90`).
    -   Border: Thin, subtle (`border-slate-200` dark: `border-slate-700`).
    -   Rounded: `rounded-2xl`.

### 7.3 Message Interface
-   **User Bubble**: Right aligned, Indigo-600 background, White text. Rounded-tl-lg.
-   **Assistant Bubble**: Left aligned, Slate-100 (dark: Slate-800) background. Rounded-tr-lg.
-   **Typing Indicator**: 3 bouncing dots (Lottie/CSS animation).
-   **Components**: Markdown rendering support (for lists/bold text).

## 8. Natural Language Flows & Examples

**Scenario 1: Simple Task Add**
> **User**: "Remind me to call Mom tomorrow."
> **AI**: (Calls `add_task(title="Call Mom", due_date="2026-01-17")`)
> **AI Reply**: "I've added 'Call Mom' to your list for tomorrow."

**Scenario 2: Contextual Query**
> **User**: "Who is logged in?"
> **AI**: (Calls `get_current_user()`) -> `{"email": "alice@company.com"}`
> **AI Reply**: "You are currently logged in as alice@company.com."

**Scenario 3: Multi-Step Reasoning**
> **User**: "Delete the gym task and add a Yoga task instead."
> **AI**: (Reasoning steps: 1. `list_tasks(status="pending")` to find 'gym'. 2. `delete_task(id=5)`. 3. `add_task(title="Yoga")`)
> **AI Reply**: "I've removed 'Gym' and added 'Yoga' to your list."

## 9. Security & User Isolation

-   **JWT Extraction**: The system relies on `Better Auth` library. Middleware decodes the JWT.
-   **Scope Enforcement**: The `user_id` extracted from the token is passed as a **Frozen** argument to the Agent runner. The runner injects this ID into every tool call. The Agent model CANNOT override this ID.
-   **Database Queries**: All SQL queries in `mcp/tools.py` must include `... WHERE user_id = :user_id`.

## 10. Error Handling & Confirmations

-   **Cohere API Failure**: Fallback message: "I'm having trouble thinking right now. Please try again."
-   **Tool Failure**: If `db.delete()` fails (e.g., ID not found), tool returns `{"error": "Task not found"}`. AI interprets this and says: "I couldn't find a task with that ID to delete."
-   **Validation**: If user says "Add task" without title, AI asks: "What task would you like to add?" (No tool call).

## 11. Acceptance Criteria

1.  **Functional**: User can perform all 5 operations (C.R.U.D + Complete) using conversational English.
2.  **Identity**: "Who am I" returns correct email.
3.  **Visual**: Chat panel opens/closes smoothly; messages appear with correct alignment/color.
4.  **Tech**: No usage of OpenAI/Gemini libraries. Usage of `cohere` SDK confirmed.
5.  **Persistence**: Reloading the page or chat window restores previous conversation history.

---
**Approvals**:
- [x] Hackathon Judge Proxy (Claude)
- [x] Lead Architect
