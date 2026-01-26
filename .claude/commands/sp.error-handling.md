---
description: Graceful error handling and confirmations for natural, friendly chatbot interactions
handoffs:
  - label: Implement Backend
    agent: chatbot-backend-engineer
    prompt: Implement the error handling and confirmation system according to the specification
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
   - **REQUIRED**: Read FEATURE_SPEC for chatbot requirements
   - **IF EXISTS**: Read openai-agent-spec.md for agent configuration
   - **IF EXISTS**: Read conversation-persistence-spec.md for data models

3. **Error Handling & Confirmations Specification**:
   Create or verify the specification document at `{FEATURE_DIR}/error-handling-spec.md` with:

   - **Design Principles**:
     - **Always Confirm Actions**: User should know what happened
     - **Graceful Failures**: Turn errors into helpful guidance
     - **Proactive Clarification**: Ask before making assumptions
     - **Friendly Tone**: Professional but conversational
     - **Context Awareness**: Reference user's situation in responses

   - **Confirmation Templates**:

     **Task Addition Confirmations**:
     ```python
     SUCCESS_TEMPLATES = {
         'task_added': [
             "I've added '{title}' to your tasks!",
             "Task '{title}' is now on your list.",
             "Got it! I've added '{title}' to your todo list.",
             "Added: {title} ✓",
         ],
         'task_added_with_date': [
             "I've added '{title}' to your tasks for {due_date}!",
             "Task '{title}' scheduled for {due_date}.",
         ],
         'task_added_with_details': [
             "I've added '{title}' to your tasks. {description}",
         ]
     }
     ```

     **Task Completion Confirmations**:
     ```python
     SUCCESS_TEMPLATES['task_completed'] = [
         "Great! I've marked '{title}' as complete.",
         "'{title}' is done! Nice work!",
         "Completed: {title} ✓",
         "Task '{title}' marked as complete.",
     ]
     ```

     **Task Update Confirmations**:
     ```python
     SUCCESS_TEMPLATES['task_updated'] = [
         "I've updated '{title}' with your changes.",
         "Task '{title}' has been updated.",
         "Changes saved to '{title}'.",
     ]
     ```

     **Task Deletion Confirmations**:
     ```python
     SUCCESS_TEMPLATES['task_deleted'] = [
         "I've removed '{title}' from your tasks.",
         "Task '{title}' deleted.",
         "Removed: {title}",
     ]
     ```

     **List Display Confirmations**:
     ```python
     SUCCESS_TEMPLATES['tasks_listed'] = [
         "Here are your {status} tasks:",
         "You have {count} {status} task(s):",
         "Your {status} tasks:",
     ]

     SUCCESS_TEMPLATES['no_tasks'] = [
         "You don't have any {status} tasks right now.",
         "Your {status} task list is empty!",
         "No {status} tasks found.",
     ]
     ```

   - **Error Handling Templates**:

     **Task Not Found**:
     ```python
     ERROR_TEMPLATES = {
         'task_not_found': [
             "I couldn't find task #{task_id}. Would you like to see your task list?",
             "Task #{task_id} doesn't exist. Let me show you your current tasks:",
             "I don't see task #{task_id}. Here's what you have:",
         ],
         'task_not_found_with_recovery': [
             "I couldn't find task #{task_id}. Did you mean one of these?\n{similar_tasks}",
         ]
     }
     ```

     **Unauthorized Access**:
     ```python
     ERROR_TEMPLATES['unauthorized'] = [
         "I can't access that task. It might belong to another user.",
         "That task isn't in your list.",
     ]
     ```

     **Invalid Input**:
     ```python
     ERROR_TEMPLATES['invalid_date'] = [
         "I couldn't understand that date. Please use a format like 'tomorrow', 'Jan 15', or '2026-01-15'.",
         "That date format isn't clear to me. Try 'next Monday' or 'January 15'.",
     ]

     ERROR_TEMPLATES['missing_title'] = [
         "What would you like to name this task?",
         "I need a title for the task. What should I call it?",
     ]

     ERROR_TEMPLATES['invalid_task_id'] = [
         "Please provide a valid task number.",
         "I need a task ID to complete that action.",
     ]
     ```

     **Ambiguous Requests**:
     ```python
     ERROR_TEMPLATES['ambiguous_complete'] = [
         "Which task would you like to mark as complete? Here's your list:\n{task_list}",
         "I see you have {count} pending tasks. Which one should I complete?\n{task_list}",
     ]

     ERROR_TEMPLATES['ambiguous_update'] = [
         "Which task would you like to update? Please specify the task number or name.",
         "I need to know which task to update. Here are your tasks:\n{task_list}",
     ]

     ERROR_TEMPLATES['ambiguous_delete'] = [
         "Which task should I delete? Please specify the task ID or name.",
     ]
     ```

     **Database/System Errors**:
     ```python
     ERROR_TEMPLATES['database_error'] = [
         "I'm having trouble connecting to the database. Please try again in a moment.",
         "Something went wrong on my end. Could you try that again?",
     ]

     ERROR_TEMPLATES['rate_limit'] = [
         "I'm getting too many requests right now. Please wait a moment and try again.",
     ]

     ERROR_TEMPLATES['timeout'] = [
         "That took longer than expected. Please try again.",
     ]

     ERROR_TEMPLATES['unknown_error'] = [
         "I encountered an unexpected error. Please try again or contact support if this persists.",
         "Something went wrong. Let's try that again.",
     ]
     ```

   - **Clarification Templates**:

     **Before Action**:
     ```python
     CLARIFICATION_TEMPLATES = {
         'confirm_delete': [
             "Are you sure you want to delete '{title}'? (yes/no)",
             "Delete '{title}'? This can't be undone. (yes/no)",
         ],
         'confirm_bulk_action': [
             "You want to {action} {count} tasks. Confirm? (yes/no)",
         ],
         'unclear_intent': [
             "I'm not sure what you'd like me to do. You can ask me to:\n"
             "- Add a task\n"
             "- List your tasks\n"
             "- Complete a task\n"
             "- Update a task\n"
             "- Delete a task\n"
             "What would you like?",
         ],
         'need_more_info': [
             "I need a bit more information. {what_missing}",
         ]
     }
     ```

     **Proactive Suggestions**:
     ```python
     SUGGESTION_TEMPLATES = {
         'overdue_tasks': [
             "You have {count} overdue task(s). Would you like to see them?",
         ],
         'many_pending': [
             "You have {count} pending tasks. Would you like to mark any as complete?",
         ],
         'similar_task_exists': [
             "You already have a task called '{title}'. Add anyway? (yes/no)",
         ],
         'empty_list_suggestion': [
             "Your task list is empty! What would you like to work on?",
         ]
     }
     ```

4. **Implementation Architecture**:

   **Response Builder Service**:
   ```python
   # services/response_builder.py
   from typing import Dict, List, Optional
   import random

   class ResponseBuilder:
       """
       Centralized response generation with templates and tone consistency.
       """

       def __init__(self, templates: Dict[str, List[str]]):
           self.success_templates = templates.get('success', {})
           self.error_templates = templates.get('error', {})
           self.clarification_templates = templates.get('clarification', {})
           self.suggestion_templates = templates.get('suggestion', {})

       def build_success(
           self,
           action: str,
           context: Dict[str, any],
           random_choice: bool = True
       ) -> str:
           """
           Build success confirmation message.

           Args:
               action: 'task_added', 'task_completed', etc.
               context: {'title': '...', 'due_date': '...', etc.}
               random_choice: Use random template for variety

           Returns:
               Formatted confirmation message
           """
           templates = self.success_templates.get(action, [])
           if not templates:
               return "Action completed successfully."

           template = random.choice(templates) if random_choice else templates[0]
           return template.format(**context)

       def build_error(
           self,
           error_type: str,
           context: Dict[str, any],
           include_recovery: bool = True
       ) -> str:
           """
           Build error message with recovery suggestions.
           """
           templates = self.error_templates.get(error_type, [])
           if not templates:
               return "An error occurred."

           template = random.choice(templates)
           message = template.format(**context)

           # Add recovery suggestion if applicable
           if include_recovery and error_type in ['task_not_found', 'ambiguous_complete']:
               message += "\n\n" + self._build_recovery_suggestion(error_type, context)

           return message

       def build_clarification(self, clarification_type: str, context: Dict) -> str:
           """
           Build clarification question.
           """
           templates = self.clarification_templates.get(clarification_type, [])
           if not templates:
               return "Could you clarify?"

           template = random.choice(templates)
           return template.format(**context)

       def build_suggestion(self, suggestion_type: str, context: Dict) -> str:
           """
           Build proactive suggestion.
           """
           templates = self.suggestion_templates.get(suggestion_type, [])
           if not templates:
               return ""

           template = random.choice(templates)
           return template.format(**context)

       def _build_recovery_suggestion(self, error_type: str, context: Dict) -> str:
           """
           Build recovery suggestion based on error type.
           """
           if error_type == 'task_not_found':
               return "Use 'list tasks' to see your current tasks."
           elif error_type == 'ambiguous_complete':
               return "Specify the task ID like 'complete task #3'."
           return ""
   ```

   **Error Handler Service**:
   ```python
   # services/error_handler.py
   from typing import Optional, Tuple
   from exceptions import (
       TaskNotFoundError,
       UnauthorizedError,
       ValidationError,
       DatabaseError
   )

   class ErrorHandler:
       """
       Centralized error handling with context-aware recovery.
       """

       def __init__(self, response_builder: ResponseBuilder):
           self.response_builder = response_builder

       async def handle_task_error(
           self,
           error: Exception,
           user_id: str,
           context: Dict
       ) -> Tuple[str, Optional[Dict]]:
           """
           Handle task-related errors and return friendly message + recovery data.

           Returns:
               (error_message, recovery_data)
           """
           if isinstance(error, TaskNotFoundError):
               return await self._handle_task_not_found(error, user_id, context)
           elif isinstance(error, UnauthorizedError):
               return self._handle_unauthorized(error, context)
           elif isinstance(error, ValidationError):
               return self._handle_validation_error(error, context)
           elif isinstance(error, DatabaseError):
               return self._handle_database_error(error, context)
           else:
               return self._handle_unknown_error(error, context)

       async def _handle_task_not_found(
           self,
           error: TaskNotFoundError,
           user_id: str,
           context: Dict
       ) -> Tuple[str, Dict]:
           """
           Task not found: Show user's current tasks as recovery.
           """
           # Fetch user's tasks for recovery
           tasks = await task_service.list_tasks(user_id, status='pending')

           error_context = {
               'task_id': context.get('task_id'),
               'similar_tasks': self._format_task_list(tasks[:5])
           }

           message = self.response_builder.build_error(
               'task_not_found_with_recovery',
               error_context,
               include_recovery=True
           )

           return message, {'tasks': tasks}

       def _handle_validation_error(
           self,
           error: ValidationError,
           context: Dict
       ) -> Tuple[str, None]:
           """
           Validation error: Explain what's wrong and how to fix.
           """
           if 'date' in str(error):
               error_type = 'invalid_date'
           elif 'title' in str(error):
               error_type = 'missing_title'
           else:
               error_type = 'invalid_input'

           message = self.response_builder.build_error(error_type, context)
           return message, None

       def _format_task_list(self, tasks: List[Task]) -> str:
           """
           Format tasks for display in error messages.
           """
           if not tasks:
               return "You don't have any tasks right now."

           lines = []
           for task in tasks:
               status = "✓" if task.completed else "○"
               lines.append(f"{status} #{task.id}: {task.title}")

           return "\n".join(lines)
   ```

5. **Integration with Agent**:

   **Agent System Prompt Enhancement**:
   ```python
   SYSTEM_PROMPT = """
   You are a helpful task management assistant with a friendly, professional tone.

   **Confirmation Rules**:
   - Always confirm successful actions explicitly
   - Use natural, conversational language
   - Include specific details (task title, date, etc.)

   **Error Handling Rules**:
   - Never show technical error messages to users
   - Turn errors into helpful guidance
   - Offer recovery suggestions (list tasks, try again, etc.)

   **Clarification Rules**:
   - Ask for clarification when intent is unclear
   - List options when there are multiple choices
   - Suggest similar tasks if the requested one isn't found

   **Tone Guidelines**:
   - Friendly but professional
   - Concise (1-3 sentences usually)
   - Encouraging and supportive
   - No excessive emojis (1-2 max per message)

   **Examples**:

   Good: "I've added 'Buy groceries' to your tasks for tomorrow!"
   Bad: "Task created successfully. ID: 123"

   Good: "I couldn't find task #5. Here are your current tasks: ..."
   Bad: "Error: Task ID 5 not found in database"

   Good: "Which task would you like to complete? You have: 1. Write report, 2. Call client"
   Bad: "Ambiguous request. Specify task ID."
   """
   ```

   **Chat Endpoint with Error Handling**:
   ```python
   # api/chat.py
   @router.post("/{user_id}/chat")
   async def chat(
       user_id: str,
       request: ChatRequest,
       current_user: User = Depends(verify_jwt),
       db: AsyncSession = Depends(get_db)
   ):
       try:
           # ... existing conversation logic ...

           # Run agent
           response = await openai_agent.run(messages, user_id)

           # Check if response includes error indicators
           if response.contains_error_recovery:
               # Agent detected error, let it handle naturally
               pass

           return {
               "conversation_id": conversation.id,
               "message": response.content,
               "tool_calls": response.tool_calls
           }

       except TaskNotFoundError as e:
           # Let error handler create friendly message
           message, recovery_data = await error_handler.handle_task_error(
               e, user_id, {'task_id': request.task_id}
           )

           # Save error interaction to conversation
           await message_service.save_assistant_message(
               conversation_id=conversation.id,
               content=message,
               tool_calls=None,
               tool_results={'error': True, 'type': 'task_not_found'},
               db=db
           )

           return {
               "conversation_id": conversation.id,
               "message": message,
               "recovery_data": recovery_data
           }

       except ValidationError as e:
           message, _ = await error_handler.handle_task_error(
               e, user_id, request.dict()
           )
           return {"message": message, "error": True}

       except Exception as e:
           logger.error(f"Unexpected error: {e}")
           message = "Something went wrong. Let's try that again."
           return {"message": message, "error": True}
   ```

6. **Testing Strategy**:

   **Unit Tests**:
   ```python
   # tests/test_response_builder.py
   def test_build_success_task_added():
       builder = ResponseBuilder(templates)
       message = builder.build_success(
           'task_added',
           {'title': 'Buy groceries'}
       )
       assert 'Buy groceries' in message
       assert message.endswith('!')

   def test_build_error_task_not_found():
       builder = ResponseBuilder(templates)
       message = builder.build_error(
           'task_not_found',
           {'task_id': 5}
       )
       assert '#5' in message or 'task 5' in message.lower()
       assert 'list' in message.lower()
   ```

   **Integration Tests**:
   ```python
   # tests/test_error_handling_flow.py
   async def test_task_not_found_shows_list():
       response = await client.post(
           "/api/user123/chat",
           json={"message": "complete task #999"}
       )
       assert response.status_code == 200
       assert "couldn't find" in response.json()['message'].lower()
       assert "recovery_data" in response.json()
   ```

7. **Validation Checklist**:
   - [ ] Response builder with success templates
   - [ ] Error handler with recovery suggestions
   - [ ] Agent system prompt includes tone guidelines
   - [ ] All success actions have confirmations
   - [ ] Task not found shows user's task list
   - [ ] Ambiguous requests ask for clarification
   - [ ] Validation errors explain what's wrong
   - [ ] Database errors have friendly messages
   - [ ] No technical jargon in user-facing messages
   - [ ] Tone is friendly, helpful, professional
   - [ ] Recovery suggestions are actionable
   - [ ] Tests cover all error scenarios

8. **Example Interactions**:

   **Success Flow**:
   ```
   User: "Add buy groceries to my tasks"
   Assistant: "I've added 'Buy groceries' to your tasks!"

   User: "List my tasks"
   Assistant: "Here are your pending tasks:
   ○ #1: Buy groceries
   ○ #2: Write report
   ○ #3: Call client"

   User: "Complete the first one"
   Assistant: "Great! I've marked 'Buy groceries' as complete. Nice work!"
   ```

   **Error Recovery Flow**:
   ```
   User: "Complete task 999"
   Assistant: "I couldn't find task #999. Here are your current tasks:
   ○ #1: Buy groceries
   ○ #2: Write report
   ○ #3: Call client

   Which one would you like to complete?"

   User: "The first one"
   Assistant: "Great! I've marked 'Buy groceries' as complete."
   ```

   **Clarification Flow**:
   ```
   User: "Update my task"
   Assistant: "Which task would you like to update? Here's your list:
   ○ #1: Buy groceries
   ○ #2: Write report
   ○ #3: Call client"

   User: "Number 2"
   Assistant: "What would you like to change about 'Write report'?"

   User: "Change the title to Complete quarterly report"
   Assistant: "I've updated the task title to 'Complete quarterly report'."
   ```

9. **Documentation**:
   Create `{FEATURE_DIR}/error-handling-usage.md` with:
   - Template customization guide
   - Adding new error types
   - Testing error scenarios
   - Tone guidelines for new messages
   - Localization considerations

10. **Handoff to Implementation**:
    - If the user approves, trigger the chatbot-backend-engineer agent
    - Pass the specification and project context
    - Monitor implementation progress
    - Validate against the checklist above

## Key Rules

- **Always Confirm**: Every action gets a confirmation
- **No Technical Jargon**: Users see friendly messages, not error codes
- **Proactive Recovery**: Suggest next steps when errors occur
- **Consistent Tone**: Friendly, helpful, professional across all messages
- **Context Aware**: Reference user's situation in responses

## Success Criteria

The error handling system is complete when:
1. All successful actions have friendly confirmations
2. All errors result in helpful, actionable messages
3. Ambiguous requests trigger clarification questions
4. No technical error messages reach users
5. Tone is consistently friendly and professional
6. Recovery suggestions are provided for failures
7. Tests pass for all error scenarios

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
