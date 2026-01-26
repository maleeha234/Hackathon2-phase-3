---
id: 001
title: phase-3-constitution-update
stage: constitution
date: 2026-01-16
surface: agent
model: claude-sonnet-4-5
feature: ai-todo-chatbot
branch: main
user: Sheheryar
command: /sp.constitution
labels: [constitution, phase-iii, cohere, mcp]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
 - .claude/commands/sp.cohere-agent.md
tests:
 - none
---

## Prompt

AI Todo Chatbot Integration for The Evolution of Todo – Phase III: Full-Stack Web Application

Target audience: Hackathon judges evaluating cutting-edge agentic AI integrations, developers building intelligent productivity tools, and AI agents (Claude Code) implementing via Spec-Kit Plus in a monorepo.

Focus: Create a comprehensive, authoritative constitution that seamlessly integrates a powerful AI-powered chatbot into the existing Phase II full-stack backend (FastAPI + Neon DB + Better Auth). The chatbot must handle all core task functionalities (add, delete, mark complete, update, list) through natural language, provide user email info from the logged-in session, and offer full conversational control. Replace OpenAI Agents SDK with Cohere’s API for AI logic — adapt any agent-like code to use Cohere’s chat/completions endpoint for tool calling and reasoning. This document serves as the foundational governance for Phase III, ensuring stateless architecture, MCP tools for task operations, and persistent conversation state in the database.

Success criteria:

Defines a chatbot with full functionality: natural language task management (CRUD + complete), user email queries (e.g., “Who am I?” → “Logged in as example@email.com
”), confirmations, error handling, and graceful responses.
Integrates seamlessly into existing backend: single stateless /api/user_id/chat endpoint, MCP tools exposed, Cohere API for AI reasoning/tool invocation.

Adapts OpenAI-style agent behavior to Cohere API: use Cohere’s chat endpoint for multi-turn conversations with tool calls.

Ensures multi-user security: JWT auth for user_id, task isolation, conversation persistence per user.

Generates a complete Markdown file (constitution.md) version v3.0 placed at repository root — ready to guide all Phase III specs, plans, agents, and implementations.

Resulting chatbot feels intelligent, helpful, and production-ready: handles complex queries (e.g., “Add weekly meeting and list pending tasks”) by chainintegrate into existing monorepo: extend /backend with MCP server and chat endpoint; add ChatKit to /frontend if needed.

Dependencies limited to: Existing stack (FastAPI, SQLModel, Neon PostgreSQL, Better Auth) +
Cohere API (for AI chat/completions), Official MCP SDK (for tools), no additional frameworks.

Cohere Adaptation: Use Cohere’s API key for all AI calls; simulate agent/tool-calling by structuring prompts to reason step-by-step and output tool invocation JSON.

Stateless: No server state — persist conversations/messages in DB.

No manual coding: All via Claude Code agents/skills.

Keep concise yet exhaustive (under 3000 words).

Reference Phase I/II briefly as completed foundation.

Specific Sections Required:

Project Overview
Summarize evolution to AI chatbot, objective: natural language task management with full functionality.

Core Requirements
Conversational interface for 5 basic features, user email queries, stateless endpoint.

Chatbot Functionality & Natural Language Handling
Detail flows, examples (e.g., “Add task” → add_task tool), confirmations, errors.

Authentication & Security
JWT for user_id/email extraction, isolation in tools/conversations.

Non-Functional Requirements
Clean code, async ops, scalability, graceful errors.
6. Technology Stack and Tools – Extend Phase II: Cohere API for AI, MCP SDK for tools, ChatKit frontend.

7. Development Workflow – Agentic: spec → plan → tasks → Claude Code; Cohere API key usage.

8. Monorepo Updates – Extend structure: add chatbot routes, DB models (Conversation, Message).

9. Database Extensions – New models: Conversation (user_id, id), Message (conversation_id, role, content).

10. MCP Tools Specification – Exact 5 tools with params/returns, stateless DB interaction.

11. Cohere API Adaptation – Detail how to adapt agent logic: prompt Cohere for reasoning/tool calls, parse JSON output.

12. Guiding Principles – AI-first, stateless, security, no manual code, hackathon transparency.

13. Deliverables and Success Criteria

## Response snapshot

Created Phase III Constitution v3.0 defining the AI Todo Chatbot architecture.

Key features:
- AI-First & Stateless Architecture (Cohere + MCP)
- Security & User Isolation (JWT + Data Partitioning)
- Spec-Driven Development
- Natural Language UX
- Clean Monorepo Architecture

Also updated `sp.cohere-agent` skill to align with the new requirement to replace OpenAI with Cohere.

## Outcome

- ✅ Impact: Established governance for Phase III AI Chatbot
- 🧪 Tests: None (Docs only)
- 📁 Files: .specify/memory/constitution.md, .claude/commands/sp.cohere-agent.md
- 🔁 Next prompts: /sp.spec (create feature spec)
- 🧠 Reflection: Proactively updated skills to match constitution ensures alignment.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): null
