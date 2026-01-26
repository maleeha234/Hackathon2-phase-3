---
title: AI Todo Chatbot - Tasks
version: 1.0
date: 2026-01-16
status: APPROVED
author: Claude Code (Task-Generator Agent)
feature: ai-todo-chatbot
---

# Tasks

## Phase 1: Foundation & Database Extensions
**Goal**: Establish the persistent storage layer for conversation history.

- [ ] T001 [Setup] Install `cohere` and `alembic` dependencies
- [ ] T002 [US1] Create `Conversation` SQLModel in `backend/models/conversation.py`
- [ ] T003 [US1] Create `Message` SQLModel in `backend/models/message.py`
- [ ] T004 [US1] Create Alembic migration revision for new tables
- [ ] T005 [US1] Apply database migrations to Neon DB
- [ ] T006 [US1] Implement `HistoryService` in `backend/services/history_service.py` (load/save methods)

## Phase 2: MCP-Style Tools Integration
**Goal**: Implement the stateless toolset for the AI.

- [ ] T007 [US2] Implement `BaseTool` class in `backend/mcp/base.py` (with DB session & user_id injection)
- [ ] T008 [US2] Implement `add_task` tool in `backend/mcp/tools.py`
- [ ] T009 [P] [US2] Implement `delete_task` and `complete_task` tools in `backend/mcp/tools.py`
- [ ] T010 [P] [US2] Implement `list_tasks` tool in `backend/mcp/tools.py`
- [ ] T011 [P] [US2] Implement `update_task` tool in `backend/mcp/tools.py`
- [ ] T012 [US2] Implement `get_current_user` tool in `backend/mcp/tools.py`
- [ ] T013 [US2] Create unit tests for all tools in `backend/tests/test_mcp_tools.py`

## Phase 3: Cohere Integration Core
**Goal**: Connect the "Brain" and establish the reasoning loop.

- [ ] T014 [US3] Implement `CohereClient` wrapper in `backend/agents/cohere_client.py`
- [ ] T015 [US3] Implement `ChatPreamble` builder in `backend/agents/prompts.py`
- [ ] T016 [US3] Implement Tool Schema Converter (Pydantic -> Cohere JSON) in `backend/agents/tools_adapter.py`
- [ ] T017 [US3] Implement the Re-Act Loop (Model->Tool->Model) in `backend/agents/runner.py`
- [ ] T018 [US3] Create `POST /api/{user_id}/chat` endpoint in `backend/api/chat.py`
- [ ] T019 [US3] Integration test for Chat Endpoint (Mocked Cohere) in `backend/tests/test_chat_api.py`

## Phase 4: Frontend ChatKit UI
**Goal**: Build the visual interface components.

- [ ] T020 [US4] Create `ChatContext` and `useChat` hook in `frontend/src/lib/hooks/useChat.ts`
- [ ] T021 [US4] Implement `FloatingChatButton` component in `frontend/src/components/chat/FloatingChatButton.tsx`
- [ ] T022 [US4] Implement `ChatPanel` layout component in `frontend/src/components/chat/ChatPanel.tsx`
- [ ] T023 [P] [US4] Implement `MessageBubble` component in `frontend/src/components/chat/MessageBubble.tsx`
- [ ] T024 [P] [US4] Implement `MessageList` with auto-scroll in `frontend/src/components/chat/MessageList.tsx`
- [ ] T025 [P] [US4] Implement `MessageInput` component in `frontend/src/components/chat/MessageInput.tsx`
- [ ] T026 [US4] Add Markdown rendering support (react-markdown) to bubbles

## Phase 5: Integration & Polish
**Goal**: Final assembly and refinement.

- [ ] T027 [US5] Connect Frontend `FloatingChatButton` to global layout
- [ ] T028 [US5] Implement Typing Indicators (`Lottie` or CSS animation)
- [ ] T029 [US5] Implement Tool Call visualization badges in chat stream
- [ ] T030 [Polish] Add Glassmorphic styles and slide-in animations (Framer Motion)
- [ ] T031 [Polish] Verify Mobile Responsiveness
- [ ] T032 [Polish] Audit Accessibility (ARIA labels)
- [ ] T033 [Final] Perform End-to-End manual testing of all user stories

---

## Dependencies

1.  **Phase 1** (Database) blocks **Phase 2** (Tools) and **Phase 3** (Core).
2.  **Phase 2** (Tools) blocks **Phase 3** (Core).
3.  **Phase 3** (Core) blocks full functionality of **Phase 4** (Frontend), though UI can be built with mocks.
4.  **Phase 4** (Frontend) blocks **Phase 5** (Integration).

## Parallel Execution Examples

-   **Backend**: `T009`, `T010`, `T011` (Tool implementation) can run in parallel once `BaseTool` (T007) is done.
-   **Frontend**: `T023`, `T024`, `T025` (UI Components) can run in parallel.
-   **Full Stack**: Phase 3 (Backend Core) and Phase 4 (Frontend UI) can technically run in parallel if the API contract is strictly agreed upon.

## Implementation Strategy

We will follow a **"Backend-First"** strategy to ensure the AI logic is robust before building the UI.
1.  **Foundation**: Get the DB ready.
2.  **Logic**: Build the tools and the AI runner. Verify via `curl`.
3.  **UI**: Build the beautiful interface and connect it to the working backend.
4.  **Polish**: Make it feel magical.
