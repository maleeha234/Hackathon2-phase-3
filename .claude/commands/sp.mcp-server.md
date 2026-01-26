---
description: Setup MCP Server with official SDK, stateless tools, and SQLModel DB integration
handoffs:
  - label: Implement Backend
    agent: fastapi-backend-engineer
    prompt: Implement the MCP server according to the specification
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
   - **REQUIRED**: Read FEATURE_SPEC for MCP server requirements
   - **IF EXISTS**: Read IMPL_PLAN for tech stack and architecture
   - **IF EXISTS**: Read data-model.md for entity schemas
   - **IF EXISTS**: Read contracts/ for API specifications

3. **MCP Server Specification**:
   Create or verify the MCP server specification document at `{FEATURE_DIR}/mcp-server-spec.md` with:

   - **Server Configuration**:
     - SDK: Official MCP SDK (Python or TypeScript based on tech stack)
     - Framework: FastAPI (Python) or Express (Node.js)
     - Architecture: Stateless, database-interacting tools
     - Authentication: User-based (user_id parameter)

   - **Required Tools** (5 core operations):
     1. `add_task`: Create new task
        - Input: `user_id` (string), `title` (string), `description` (string, optional), `due_date` (ISO date, optional)
        - Output: JSON with created task details
        - Database: INSERT into tasks table with user_id constraint

     2. `list_tasks`: Retrieve user's tasks
        - Input: `user_id` (string), `status` (enum: all/pending/completed, optional)
        - Output: JSON array of task objects
        - Database: SELECT from tasks table WHERE user_id = ?

     3. `complete_task`: Mark task as completed
        - Input: `user_id` (string), `task_id` (int)
        - Output: JSON with updated task details
        - Database: UPDATE tasks SET completed = true WHERE id = ? AND user_id = ?

     4. `delete_task`: Remove task
        - Input: `user_id` (string), `task_id` (int)
        - Output: JSON confirmation message
        - Database: DELETE FROM tasks WHERE id = ? AND user_id = ?

     5. `update_task`: Modify task details
        - Input: `user_id` (string), `task_id` (int), `title` (string, optional), `description` (string, optional), `due_date` (ISO date, optional)
        - Output: JSON with updated task details
        - Database: UPDATE tasks SET ... WHERE id = ? AND user_id = ?

   - **Tool Chaining Support**:
     - Each tool returns structured JSON for downstream consumption
     - Error responses include error codes and actionable messages
     - Success responses include affected resource IDs

   - **Error Handling**:
     - User authorization errors: 403 Forbidden with message
     - Resource not found: 404 Not Found with details
     - Validation errors: 400 Bad Request with field-level errors
     - Database errors: 500 Internal Server Error with safe message
     - Graceful degradation for partial failures

4. **Project Structure Verification**:
   Ensure the following structure exists (create if missing):
   ```
   backend/
   ├── mcp/
   │   ├── __init__.py
   │   ├── server.py          # MCP server initialization
   │   ├── tools/
   │   │   ├── __init__.py
   │   │   ├── task_tools.py  # 5 task management tools
   │   │   └── base.py        # Base tool class with DB access
   │   └── schemas/
   │       ├── __init__.py
   │       └── responses.py   # JSON response schemas
   ├── models/                # SQLModel entities (existing)
   └── database.py            # DB session management (existing)
   ```

5. **Implementation Steps**:

   **Step 1: Install MCP SDK**
   - Add official MCP SDK dependency to requirements.txt or package.json
   - Document version and installation command

   **Step 2: Create Base Tool Infrastructure**
   - Implement base tool class with:
     - Database session injection
     - User ID validation
     - Error handling wrapper
     - JSON response formatting

   **Step 3: Implement 5 Task Tools**
   - Each tool as separate function following MCP SDK conventions
   - Use SQLModel for database operations
   - Enforce user_id constraints on all queries
   - Return consistent JSON structures

   **Step 4: Server Configuration**
   - Initialize MCP server with FastAPI integration
   - Register all 5 tools with proper schemas
   - Configure CORS and security middleware
   - Add health check endpoint

   **Step 5: Error Handling & Validation**
   - Input validation using Pydantic models
   - Try-catch blocks around database operations
   - Structured error responses with codes
   - Logging for debugging

   **Step 6: Testing Setup**
   - Unit tests for each tool (mocking DB)
   - Integration tests with test database
   - Tool chaining scenarios
   - Error case coverage

6. **Validation Checklist**:
   - [ ] Official MCP SDK installed and imported
   - [ ] All 5 tools registered with MCP server
   - [ ] Each tool accepts user_id parameter
   - [ ] Database queries include user_id constraints
   - [ ] JSON responses match specified schemas
   - [ ] Error handling covers all failure modes
   - [ ] Tool chaining works (output → input)
   - [ ] Tests pass for all tools
   - [ ] Server starts without errors
   - [ ] Health check endpoint responds

7. **Documentation**:
   Create `{FEATURE_DIR}/mcp-server-usage.md` with:
   - How to start the MCP server
   - Tool invocation examples (curl/Postman)
   - Tool chaining workflow examples
   - Troubleshooting common issues
   - Configuration options

8. **Handoff to Implementation**:
   - If the user approves, trigger the fastapi-backend-engineer agent
   - Pass the specification and project context
   - Monitor implementation progress
   - Validate against the checklist above

## Key Rules

- **Stateless Design**: Tools must not maintain state between calls
- **User Isolation**: Every query MUST filter by user_id
- **Official SDK**: Use MCP SDK directly, no custom protocol implementations
- **Error Safety**: Never expose internal error details to clients
- **Database Constraints**: Leverage SQLModel relationships and constraints
- **JSON Responses**: All tools return valid JSON (no plain text)

## Common Pitfalls to Avoid

- ❌ Forgetting user_id in database queries (security risk)
- ❌ Using custom MCP protocol instead of official SDK
- ❌ Returning different JSON structures from same tool
- ❌ Not handling database connection failures
- ❌ Exposing stack traces in error responses
- ❌ Skipping input validation

## Success Criteria

The MCP server setup is complete when:
1. All 5 tools are registered and callable
2. Database integration works with user isolation
3. Error handling is comprehensive and graceful
4. Tool chaining scenarios are tested
5. Documentation is clear and complete
6. The server integrates with the existing FastAPI app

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
