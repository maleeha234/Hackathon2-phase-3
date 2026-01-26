---
id: 001
title: v1-chatbot-spec-creation
stage: spec
date: 2026-01-16
surface: agent
model: claude-sonnet-4-5
feature: chatbot
branch: main
user: Sheheryar
command: /sp.specify
labels: [spec, chatbot, cohere, mcp]
links:
  spec: specs/features/chatbot/v1_chatbot.spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/features/chatbot/v1_chatbot.spec.md
tests:
 - none
---

## Prompt

 /sp.specify AI Todo Chatbot Integration for The Evolution of Todo – Phase III: Full-Stack Web Application

Target audience: Hackathon judges seeking groundbreaking, production-grade AI integrations; developers building flagship intelligent productivity apps; and AI agents delivering flawless execution via Claude Code.

Focus: Define exhaustive, zero-ambiguity, flagship-level specifications for integrating a powerful, natural-language AI Todo Chatbot into the existing full-stack application (Next.js frontend + FastAPI backend + Neon DB + Better Auth). The chatbot must have full control over all core task operations (add, delete, update, mark complete, list) and user information (e.g., “Who am I?” → reply with logged-in email), using Cohere API (not OpenAI/Gemini) for all AI reasoning and tool calling. Adapt agent-style logic from the provided OpenAI Agents SDK example to Cohere’s chat/completions endpoint. The chatbot UI must be beautifully integrated into the existing premium frontend with a floating chatbot icon/button that opens a stunning, responsive chat panel — maintaining visual harmony with the flagship UI.

Success criteria:

• Delivers a truly intelligent, delightful chatbot that feels like a personal AI assistant — understanding natural language perfectly, confirming actions, handling errors gracefully, and providing rich responses.
Achieves seamless, secure integration: single stateless POST /api/{user_id}/chat endpoint in existing FastAPI backend, Cohere-powered reasoning with tool calling, full conversation persistence in Neon DB.


Adapts the provided OpenAI Agents SDK example code to Cohere API: use Cohere chat endpoint with structured prompt engineering for step-by-step reasoning and JSON tool call output.


Exposes 5 MCP-style tools (add_task, delete_task, update_task, complete_task, list_tasks) + 1 bonus tool (get_current_user) that returns logged-in email.


Integrates a beautiful chatbot UI in frontend: floating circular button (bottom-right, premium glassmorphic style), slide-in/full-panel chat window, message bubbles matching theme, typing indicators, send button with SVG.


Ensures perfect multi-user isolation: JWT auth → user_id/email extraction → all tools and conversation history scoped to user.


Generates a complete Markdown file (v1_chatbot.spec.md) in specs/features/ and specs/api/ — so comprehensive that agents can implement a production-ready AI chatbot with zero errors.

Resulting experience feels magical: users can manage their entire todo list conversationally while enjoying the flagship visual design.

Constraints:

Format: Markdown with ultra-structured sections (Metadata, Chatbot Vision & User Experience, Cohere API Adaptation Strategy, MCP-Style Tools Specification, Database Extensions for Conversations, Backend Chat Endpoint, Frontend Chatbot UI Integration, Natural Language Examples & Flows, Security & User Isolation, Error Handling & Confirmations, TypeScript/Frontend Types, Acceptance Criteria, Detailed Wireframes & Interaction Flows).

Version: v1.0, include current date (January 06, 2026).

AI Provider: Cohere API only (via COHERE_API_KEY) — no OpenAI, Gemini, or other models.

Tools: Adapt agent logic using Cohere chat completions; prompt model to reason step-by-step, output structured JSON for tool calls, parse and execute.

Dependencies: Existing stack + cohere python library, no OpenAI Agents SDK.
Frontend Integration: Add chatbot trigger button (floating action, premium design), beautiful chat panel (glassmorphic, themed bubbles, scrollable history), real-time message streaming if possible.

Stateless backend: No server-held conversation state — persist everything in DB (Conversation + Message models).

Use async operations throughout backend.

Keep specs visionary yet surgically implementable (under 4000 words).

Specific Requirements:

1. Cohere API Adaptation

Replace OpenAI Agents SDK with direct Cohere chat calls.

Prompt engineering: Instruct Cohere to think step-by-step, identify intent, output JSON tool call if needed, or respond directly.

Parse Cohere response for tool invocation (JSON block), execute tool, feed result back if multi-step needed.

2. MCP-Style Tools (6 total)

add_task, delete_task, update_task, complete_task, list_tasks (as before)

get_current_user → returns { "email": str, "user_id": str }
3. Database Extensions

Conversation: id, user_id, created_at

Message: id, conversation_id, role ("user"/"assistant"), content, created_at

4. Backend Endpoint

POST /api/{user_id}/chat

Body: {conversation_id (optional), message: str}

Response: {conversation_id, response: str, tool_calls: array (optional)}

5. Frontend UI

Floating chatbot button (bottom-right, emerald accent, subtle pulse animation)

Slide-in chat panel (glassmorphic card, dark/light theme aware)

Message bubbles: user (right, indigo), assistant (left, slate), with timestamps

Input bar with send button (SVG paper plane)

Typing indicator, scroll to bottom, loading states

6. Natural Language Handling

Full coverage: adding tasks with/without description, listing

## Response snapshot

Created comprehensive Feature Specification v1.0 for the AI Todo Chatbot using Cohere + MCP.

Key Highlights:
- **Vision**: Glassmorphic UI meets Intelligent Agent.
- **Architecture**: Stateless, Cohere-powered, MCP tools (6 methods).
- **Security**: JWT-based isolation.
- **Tools**: Add, List, Update, Complete, Delete, Get User.
- **UI**: Floating button, chat panel, premium UX.

## Outcome

- ✅ Impact: Defined the roadmap for Phase III.
- 🧪 Tests: None (Spec only)
- 📁 Files: specs/features/chatbot/v1_chatbot.spec.md
- 🔁 Next prompts: /sp.plan
- 🧠 Reflection: Spec aligns perfectly with Constitution v3.0, enforcing Cohere usage.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): null
