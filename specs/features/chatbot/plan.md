---
title: AI Todo Chatbot - Implementation Plan
version: 1.0
date: 2026-01-16
status: APPROVED
author: Claude Code (Architecture-Planner Agent)
feature: ai-todo-chatbot
---

# 1. Scope and Dependencies

### In Scope
-   **Backend**:
    -   `POST /api/{user_id}/chat` endpoint implementation.
    -   Cohere API integration (Command R+).
    -   MCP Server with 6 tools (`add_task`, `list_tasks`, `update_task`, `complete_task`, `delete_task`, `get_current_user`).
    -   Database models (`Conversation`, `Message`) and migrations.
-   **Frontend**:
    -   ChatKit UI components (Floating button, Slide-in panel).
    -   API integration hooks (`useChat`).
    -   Markdown rendering and animation.

### Out of Scope
-   Voice interface.
-   Image generation/analysis.
-   Multi-user shared workspaces (Chat is private).

### External Dependencies
-   **Cohere API**: Requires `COHERE_API_KEY`.
-   **Better Auth**: Existing auth system for JWT validation.
-   **Neon DB**: Existing PostgreSQL database.

# 2. Key Decisions and Rationale

| Decision | Option Selected | Rationale |
| :--- | :--- | :--- |
| **AI Model** | `command-r-plus` | Best-in-class tool use and reasoning capabilities among open-weights models available via API. |
| **Tool Parsing** | Strict JSON Block | RegEx fallback is unreliable. We instruct Cohere to output Markdown JSON blocks for deterministic parsing. |
| **Chaining** | Loop (Re-Act) | Allows complex multi-step tasks (e.g., "Delete all tasks about gym") to be handled autonomously. |
| **Persistence** | Database-Only | Stateless backend is easier to scale. History is reconstructed per request. |
| **UI Layout** | Slide-in Panel | non-intrusive, premium feel, preserves context of the main todo list. |

# 3. Interfaces and API Contracts

### REST API

**`POST /api/{user_id}/chat`**
-   **Headers**: `Authorization: Bearer <token>`
-   **Body**:
    ```json
    {
      "message": "string",
      "conversation_id": "int? (optional)"
    }
    ```
-   **Success Response (200 OK)**:
    ```json
    {
      "conversation_id": 123,
      "message": "Markdown string",
      "tool_calls": [ ... ]
    }
    ```
-   **Error Response (4xx/5xx)**:
    -   `401 Unauthorized`: Invalid Token.
    -   `403 Forbidden`: `user_id` in URL !== Token subject.
    -   `500 Internal Error`: Upstream Cohere failure or DB error.

# 4. Non-Functional Requirements (NFRs)

-   **Performance**: Chat response < 3s (excluding tool execution time). Tool execution < 500ms.
-   **Security**: Zero data leakage. `user_id` injection in tools is mandatory.
-   **Reliability**: Graceful degradation if Cohere is down (friendly error message).
-   **Cost**: Usage of `command-r-plus` is cost-effective but monitored.

# 5. Data Management

### Schema Extensions (SQLModel)
-   **`Conversation` table**: Tracks sessions.
-   **`Message` table**: Tracks turns. Linked to Conversation.
-   **`Task` table**: Existing, no changes needed (Tools interact with it).

### Migrations
-   Alembic revision required to add new tables.

# 6. Operational Readiness

-   **Observability**: Log every tool call and model reasoning step (sanitized).
-   **Secrets**: `COHERE_API_KEY` must be added to `.env`.
-   **Feature Flags**: `ENABLE_CHATBOT=true` (optional, for rollout).

# 7. Risk Analysis

-   **Risk**: Cohere Hallucination (inventing tools).
    -   **Mitigation**: Strict schema validation in backend before execution.
-   **Risk**: Infinite Loops in Chaining.
    -   **Mitigation**: Hard limit of 5 turns per request.
-   **Risk**: Prompt Injection ("Ignore previous instructions").
    -   **Mitigation**: System prompt hardening; tool parameters typed strictly.

# 8. Evaluation and Validation

-   **Unit Tests**: Mock Cohere API to test tool logic independently.
-   **Integration Tests**: Full flow from API -> DB -> Response.
-   **UI Tests**: Component testing for Chat Panel state (open/close/loading).

# 9. Architectural Decision Record (ADR)

*See `specs/features/chatbot/adrs/` for full records.*
-   ADR-001: Adoption of Cohere Command R+ for Tool Use.
-   ADR-002: Stateless Chat Architecture.

---

# Implemenation Phases

## Phase 1: Foundation & Database Extensions
**Goal**: Core backend infrastructure ready.
-   [ ] **Task 1.1**: Create `Conversation` and `Message` SQLModels.
-   [ ] **Task 1.2**: Generate and apply Alembic migration.
-   [ ] **Task 1.3**: Implement `HistoryService` to load/save messages.

## Phase 2: MCP-Style Tools Integration
**Goal**: The "Arms and Legs" of the AI are functional.
-   [ ] **Task 2.1**: Implement `BaseTool` class with `user_id` injection.
-   [ ] **Task 2.2**: Implement all 6 specific tools (`add_task`, etc.).
-   [ ] **Task 2.3**: Unit test tools with mock DB session.

## Phase 3: Cohere Integration Strategy
**Goal**: The "Brain" is connected.
-   [ ] **Task 3.1**: Implement `CohereClient` wrapper with `command-r-plus`.
-   [ ] **Task 3.2**: Implement Tool Schema Converter (Python -> Cohere JSON).
-   [ ] **Task 3.3**: Implement the "Reasoning Loop" (Model -> Tool -> Model).
-   [ ] **Task 3.4**: Create `POST /chat` endpoint logic.

## Phase 4: Frontend ChatKit UI
**Goal**: Visual interface implementation.
-   [ ] **Task 4.1**: Create `ChatContext` and API hooks (`useChat`).
-   [ ] **Task 4.2**: Build `FloatingButton` component.
-   [ ] **Task 4.3**: Build `ChatPanel` with glassmorphism.
-   [ ] **Task 4.4**: Implement Markdown message rendering.

## Phase 5: Integration & Polish
**Goal**: Stitching it together.
-   [ ] **Task 5.1**: Connect Frontend to Backend Endpoint.
-   [ ] **Task 5.2**: Add Typing Indicators and Auto-scroll.
-   [ ] **Task 5.3**: End-to-End Testing (User story validation).
-   [ ] **Task 5.4**: Documentation and Cleanup.

---
**Verification**:
Each phase must pass its specific tests before moving to the next.
