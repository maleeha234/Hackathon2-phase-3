---
description: Integrate ChatKit UI components for frontend chat interface with conversation management
handoffs:
  - label: Implement Frontend
    agent: frontend-chatbot-engineer
    prompt: Implement the ChatKit UI integration according to the specification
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
   - **REQUIRED**: Read FEATURE_SPEC for chat UI requirements
   - **IF EXISTS**: Read IMPL_PLAN for frontend tech stack (Next.js, React, etc.)
   - **IF EXISTS**: Read openai-agent-spec.md for backend API endpoints
   - **IF EXISTS**: Read conversation-persistence-spec.md for data models
   - **IF EXISTS**: Read error-handling-spec.md for message formatting

3. **ChatKit UI Specification**:
   Create or verify the specification document at `{FEATURE_DIR}/chatkit-ui-spec.md` with:

   - **Technology Stack**:
     - Framework: Next.js 14+ with App Router
     - UI Library: React 18+ with TypeScript
     - Styling: Tailwind CSS + shadcn/ui components
     - State Management: React Context + useState/useReducer
     - API Client: fetch or axios with Better Auth JWT
     - Real-time: (Optional) WebSockets/SSE for streaming

   - **Component Architecture**:
     ```
     app/
     ├── chat/
     │   ├── page.tsx                    # Main chat page
     │   └── [conversationId]/
     │       └── page.tsx                # Specific conversation
     ├── components/
     │   ├── chat/
     │   │   ├── ChatInterface.tsx       # Main container
     │   │   ├── MessageList.tsx         # Scrollable message area
     │   │   ├── MessageBubble.tsx       # Individual message
     │   │   ├── MessageInput.tsx        # Input field + send button
     │   │   ├── TypingIndicator.tsx     # "Assistant is typing..."
     │   │   ├── ToolCallBadge.tsx       # Show tool execution
     │   │   ├── ConversationSidebar.tsx # List of conversations
     │   │   └── ConversationHeader.tsx  # Title + actions
     │   └── ui/                         # shadcn/ui components
     ├── lib/
     │   ├── api/
     │   │   ├── chat.ts                 # Chat API client
     │   │   └── conversations.ts        # Conversation API client
     │   ├── hooks/
     │   │   ├── useChat.ts              # Chat logic hook
     │   │   ├── useConversations.ts     # Conversation management
     │   │   └── useAutoScroll.ts        # Auto-scroll to bottom
     │   └── types/
     │       └── chat.ts                 # TypeScript interfaces
     └── contexts/
         └── ChatContext.tsx             # Global chat state
     ```

   - **Core Components Specification**:

     **1. ChatInterface Component**:
     ```tsx
     // components/chat/ChatInterface.tsx
     interface ChatInterfaceProps {
       conversationId?: number;
       userId: string;
     }

     export function ChatInterface({ conversationId, userId }: ChatInterfaceProps) {
       const { messages, sendMessage, isLoading, error } = useChat(conversationId, userId);

       return (
         <div className="flex h-screen">
           <ConversationSidebar userId={userId} currentConversationId={conversationId} />
           <div className="flex-1 flex flex-col">
             <ConversationHeader conversationId={conversationId} />
             <MessageList messages={messages} isLoading={isLoading} />
             <MessageInput onSend={sendMessage} disabled={isLoading} />
           </div>
         </div>
       );
     }
     ```

     **2. MessageList Component**:
     ```tsx
     // components/chat/MessageList.tsx
     interface Message {
       id: number;
       role: 'user' | 'assistant' | 'system';
       content: string;
       tool_calls?: ToolCall[];
       created_at: string;
     }

     export function MessageList({ messages, isLoading }: MessageListProps) {
       const messagesEndRef = useRef<HTMLDivElement>(null);

       useEffect(() => {
         // Auto-scroll to bottom on new messages
         messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
       }, [messages]);

       return (
         <div className="flex-1 overflow-y-auto p-4 space-y-4">
           {messages.map((message) => (
             <MessageBubble key={message.id} message={message} />
           ))}
           {isLoading && <TypingIndicator />}
           <div ref={messagesEndRef} />
         </div>
       );
     }
     ```

     **3. MessageBubble Component**:
     ```tsx
     // components/chat/MessageBubble.tsx
     export function MessageBubble({ message }: MessageBubbleProps) {
       const isUser = message.role === 'user';

       return (
         <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
           <div
             className={`max-w-[70%] rounded-lg p-3 ${
               isUser
                 ? 'bg-blue-500 text-white'
                 : 'bg-gray-100 text-gray-900 dark:bg-gray-800 dark:text-gray-100'
             }`}
           >
             {/* Message content */}
             <div className="whitespace-pre-wrap">{message.content}</div>

             {/* Tool calls (if any) */}
             {message.tool_calls && message.tool_calls.length > 0 && (
               <div className="mt-2 space-y-1">
                 {message.tool_calls.map((tool, idx) => (
                   <ToolCallBadge key={idx} toolCall={tool} />
                 ))}
               </div>
             )}

             {/* Timestamp */}
             <div className={`text-xs mt-1 ${isUser ? 'text-blue-100' : 'text-gray-500'}`}>
               {formatTime(message.created_at)}
             </div>
           </div>
         </div>
       );
     }
     ```

     **4. MessageInput Component**:
     ```tsx
     // components/chat/MessageInput.tsx
     export function MessageInput({ onSend, disabled }: MessageInputProps) {
       const [message, setMessage] = useState('');

       const handleSubmit = (e: React.FormEvent) => {
         e.preventDefault();
         if (message.trim() && !disabled) {
           onSend(message);
           setMessage('');
         }
       };

       const handleKeyDown = (e: React.KeyboardEvent) => {
         // Send on Enter, new line on Shift+Enter
         if (e.key === 'Enter' && !e.shiftKey) {
           e.preventDefault();
           handleSubmit(e);
         }
       };

       return (
         <form onSubmit={handleSubmit} className="border-t p-4">
           <div className="flex gap-2">
             <textarea
               value={message}
               onChange={(e) => setMessage(e.target.value)}
               onKeyDown={handleKeyDown}
               placeholder="Type your message... (Shift+Enter for new line)"
               disabled={disabled}
               className="flex-1 resize-none rounded-lg border p-2 focus:outline-none focus:ring-2"
               rows={1}
             />
             <button
               type="submit"
               disabled={disabled || !message.trim()}
               className="px-4 py-2 bg-blue-500 text-white rounded-lg disabled:opacity-50"
             >
               Send
             </button>
           </div>
         </form>
       );
     }
     ```

     **5. ConversationSidebar Component**:
     ```tsx
     // components/chat/ConversationSidebar.tsx
     export function ConversationSidebar({ userId, currentConversationId }: SidebarProps) {
       const { conversations, createConversation, deleteConversation } = useConversations(userId);

       return (
         <aside className="w-64 border-r bg-gray-50 dark:bg-gray-900 flex flex-col">
           {/* Header */}
           <div className="p-4 border-b">
             <button
               onClick={() => createConversation()}
               className="w-full py-2 bg-blue-500 text-white rounded-lg"
             >
               + New Chat
             </button>
           </div>

           {/* Conversation list */}
           <div className="flex-1 overflow-y-auto p-2">
             {conversations.map((conv) => (
               <Link
                 key={conv.id}
                 href={`/chat/${conv.id}`}
                 className={`block p-3 rounded-lg mb-2 hover:bg-gray-200 dark:hover:bg-gray-800 ${
                   conv.id === currentConversationId ? 'bg-gray-200 dark:bg-gray-800' : ''
                 }`}
               >
                 <div className="font-medium truncate">{conv.name || 'New Chat'}</div>
                 <div className="text-xs text-gray-500">
                   {formatDate(conv.updated_at)}
                 </div>
               </Link>
             ))}
           </div>
         </aside>
       );
     }
     ```

     **6. ToolCallBadge Component**:
     ```tsx
     // components/chat/ToolCallBadge.tsx
     interface ToolCall {
       tool: string;
       arguments: Record<string, any>;
       result?: { status: string; data?: any };
     }

     export function ToolCallBadge({ toolCall }: ToolCallBadgeProps) {
       const icons = {
         add_task: '➕',
         list_tasks: '📋',
         complete_task: '✅',
         update_task: '✏️',
         delete_task: '🗑️',
       };

       const icon = icons[toolCall.tool as keyof typeof icons] || '🔧';
       const success = toolCall.result?.status === 'success';

       return (
         <div
           className={`inline-flex items-center gap-1 px-2 py-1 rounded text-xs ${
             success ? 'bg-green-100 text-green-800' : 'bg-gray-200 text-gray-800'
           }`}
         >
           <span>{icon}</span>
           <span>{formatToolName(toolCall.tool)}</span>
           {success && <span>✓</span>}
         </div>
       );
     }
     ```

   - **Custom Hooks**:

     **useChat Hook**:
     ```tsx
     // lib/hooks/useChat.ts
     interface UseChatReturn {
       messages: Message[];
       sendMessage: (content: string) => Promise<void>;
       isLoading: boolean;
       error: string | null;
       conversationId: number | null;
     }

     export function useChat(initialConversationId?: number, userId?: string): UseChatReturn {
       const [messages, setMessages] = useState<Message[]>([]);
       const [conversationId, setConversationId] = useState<number | null>(initialConversationId || null);
       const [isLoading, setIsLoading] = useState(false);
       const [error, setError] = useState<string | null>(null);

       // Load conversation history
       useEffect(() => {
         if (conversationId) {
           loadHistory();
         }
       }, [conversationId]);

       const loadHistory = async () => {
         try {
           const response = await fetch(
             `/api/${userId}/conversations/${conversationId}/messages`,
             {
               headers: {
                 Authorization: `Bearer ${getAuthToken()}`,
               },
             }
           );
           const data = await response.json();
           setMessages(data.messages);
         } catch (err) {
           setError('Failed to load conversation history');
         }
       };

       const sendMessage = async (content: string) => {
         if (!userId) return;

         setIsLoading(true);
         setError(null);

         // Optimistic update
         const userMessage: Message = {
           id: Date.now(),
           role: 'user',
           content,
           created_at: new Date().toISOString(),
         };
         setMessages((prev) => [...prev, userMessage]);

         try {
           const response = await fetch(`/api/${userId}/chat`, {
             method: 'POST',
             headers: {
               'Content-Type': 'application/json',
               Authorization: `Bearer ${getAuthToken()}`,
             },
             body: JSON.stringify({
               message: content,
               conversation_id: conversationId,
             }),
           });

           const data = await response.json();

           // Update conversation ID if new
           if (!conversationId && data.conversation_id) {
             setConversationId(data.conversation_id);
           }

           // Add assistant response
           const assistantMessage: Message = {
             id: Date.now() + 1,
             role: 'assistant',
             content: data.message,
             tool_calls: data.tool_calls,
             created_at: new Date().toISOString(),
           };
           setMessages((prev) => [...prev, assistantMessage]);
         } catch (err) {
           setError('Failed to send message');
           // Remove optimistic user message on error
           setMessages((prev) => prev.slice(0, -1));
         } finally {
           setIsLoading(false);
         }
       };

       return { messages, sendMessage, isLoading, error, conversationId };
     }
     ```

     **useConversations Hook**:
     ```tsx
     // lib/hooks/useConversations.ts
     export function useConversations(userId: string) {
       const [conversations, setConversations] = useState<Conversation[]>([]);
       const [isLoading, setIsLoading] = useState(true);

       useEffect(() => {
         loadConversations();
       }, [userId]);

       const loadConversations = async () => {
         try {
           const response = await fetch(`/api/${userId}/conversations`, {
             headers: { Authorization: `Bearer ${getAuthToken()}` },
           });
           const data = await response.json();
           setConversations(data.conversations);
         } catch (err) {
           console.error('Failed to load conversations:', err);
         } finally {
           setIsLoading(false);
         }
       };

       const createConversation = async (name?: string) => {
         try {
           const response = await fetch(`/api/${userId}/conversations`, {
             method: 'POST',
             headers: {
               'Content-Type': 'application/json',
               Authorization: `Bearer ${getAuthToken()}`,
             },
             body: JSON.stringify({ name }),
           });
           const data = await response.json();
           setConversations((prev) => [data.conversation, ...prev]);
           return data.conversation;
         } catch (err) {
           console.error('Failed to create conversation:', err);
         }
       };

       const deleteConversation = async (conversationId: number) => {
         try {
           await fetch(`/api/${userId}/conversations/${conversationId}`, {
             method: 'DELETE',
             headers: { Authorization: `Bearer ${getAuthToken()}` },
           });
           setConversations((prev) => prev.filter((c) => c.id !== conversationId));
         } catch (err) {
           console.error('Failed to delete conversation:', err);
         }
       };

       return { conversations, isLoading, createConversation, deleteConversation, refresh: loadConversations };
     }
     ```

4. **Project Structure Verification**:
   Ensure the following structure exists (create if missing):
   ```
   frontend/
   ├── app/
   │   ├── chat/
   │   │   ├── page.tsx                # Chat home
   │   │   └── [conversationId]/
   │   │       └── page.tsx            # Specific chat
   │   └── api/                        # (Optional) API routes if using Next.js proxy
   ├── components/
   │   └── chat/                       # All chat components
   ├── lib/
   │   ├── api/                        # API clients
   │   ├── hooks/                      # Custom hooks
   │   └── types/                      # TypeScript types
   └── contexts/
       └── ChatContext.tsx             # Global state
   ```

5. **Implementation Steps**:

   **Step 1: Setup TypeScript Types**
   - Define Message, Conversation, ToolCall interfaces
   - Define API request/response types
   - Export from `lib/types/chat.ts`

   **Step 2: Create API Client**
   - Implement chat API functions (sendMessage, loadHistory)
   - Implement conversation API functions (list, create, delete)
   - Add JWT token management
   - Add error handling and retry logic

   **Step 3: Build Core Components**
   - MessageBubble (user/assistant styling)
   - MessageList (scrollable with auto-scroll)
   - MessageInput (textarea with keyboard shortcuts)
   - TypingIndicator (animated dots)

   **Step 4: Implement Custom Hooks**
   - useChat (message state, send logic, loading)
   - useConversations (list, create, delete)
   - useAutoScroll (scroll to bottom on new messages)

   **Step 5: Build Layout Components**
   - ChatInterface (main container)
   - ConversationSidebar (list of chats)
   - ConversationHeader (title, actions)
   - ToolCallBadge (show tool execution)

   **Step 6: Create Chat Pages**
   - `/chat` - Default chat page (creates new conversation)
   - `/chat/[conversationId]` - Specific conversation page
   - Handle routing and navigation

   **Step 7: Styling & Responsive Design**
   - Tailwind CSS utility classes
   - Dark mode support
   - Mobile responsive (collapse sidebar)
   - Smooth animations and transitions

   **Step 8: Error Handling UI**
   - Toast notifications for errors
   - Inline error messages
   - Retry buttons
   - Connection status indicator

   **Step 9: Advanced Features** (Optional):
   - Message streaming with SSE
   - Markdown rendering in messages
   - Code syntax highlighting
   - File upload support
   - Voice input

   **Step 10: Testing**
   - Component tests (React Testing Library)
   - Hook tests (renderHook)
   - Integration tests (E2E with Playwright)
   - Accessibility tests

6. **Validation Checklist**:
   - [ ] Chat interface renders correctly
   - [ ] Messages display with proper styling (user vs assistant)
   - [ ] Message input accepts text and sends on Enter
   - [ ] Auto-scroll to bottom on new messages
   - [ ] Conversation sidebar lists all conversations
   - [ ] New conversation button creates chat
   - [ ] Tool call badges display correctly
   - [ ] Typing indicator shows when loading
   - [ ] Error messages display gracefully
   - [ ] Dark mode works correctly
   - [ ] Mobile responsive (sidebar collapses)
   - [ ] JWT authentication works
   - [ ] Navigation between conversations works
   - [ ] Message history loads on conversation switch
   - [ ] All accessibility requirements met

7. **Example Page Implementation**:

   ```tsx
   // app/chat/[conversationId]/page.tsx
   'use client';

   import { useParams } from 'next/navigation';
   import { ChatInterface } from '@/components/chat/ChatInterface';
   import { useAuth } from '@/lib/hooks/useAuth';

   export default function ConversationPage() {
     const params = useParams();
     const { user } = useAuth();
     const conversationId = params.conversationId ? parseInt(params.conversationId as string) : undefined;

     if (!user) {
       return <div>Please log in to chat</div>;
     }

     return <ChatInterface conversationId={conversationId} userId={user.id} />;
   }
   ```

8. **Styling Guidelines**:

   **Colors**:
   - User messages: Blue background (`bg-blue-500`)
   - Assistant messages: Gray background (`bg-gray-100` light, `bg-gray-800` dark)
   - Tool badges: Green for success (`bg-green-100`), gray for pending

   **Typography**:
   - Message content: `text-sm` or `text-base`
   - Timestamps: `text-xs text-gray-500`
   - Sidebar items: `text-sm font-medium`

   **Spacing**:
   - Message bubbles: `space-y-4` between messages
   - Padding: `p-3` for message content, `p-4` for containers
   - Max width: `max-w-[70%]` for message bubbles

9. **Documentation**:
   Create `{FEATURE_DIR}/chatkit-ui-usage.md` with:
   - Component API documentation
   - Custom hook usage examples
   - Styling customization guide
   - Adding new features
   - Troubleshooting common issues

10. **Handoff to Implementation**:
    - If the user approves, trigger the frontend-chatbot-engineer agent
    - Pass the specification and project context
    - Monitor implementation progress
    - Validate against the checklist above

## Key Rules

- **Type Safety**: Use TypeScript throughout for type safety
- **Responsive**: Mobile-first design with responsive breakpoints
- **Accessibility**: Proper ARIA labels, keyboard navigation
- **Performance**: Optimize re-renders with React.memo, useMemo
- **User Experience**: Smooth animations, instant feedback
- **Dark Mode**: Support both light and dark themes
- **Error Handling**: Graceful error states with recovery options

## Common Pitfalls to Avoid

- ❌ Not auto-scrolling to bottom on new messages
- ❌ Missing loading states (no typing indicator)
- ❌ Poor mobile experience (sidebar not responsive)
- ❌ Sending messages on Shift+Enter (should add new line)
- ❌ Not showing tool execution feedback
- ❌ Missing JWT token in API requests
- ❌ Not handling empty conversation state
- ❌ Poor error message display

## Success Criteria

The ChatKit UI is complete when:
1. Users can send and receive messages
2. Conversation history persists and loads correctly
3. Sidebar shows all conversations with navigation
4. Tool calls display with badges
5. UI is responsive on mobile and desktop
6. Dark mode works correctly
7. Error states are handled gracefully
8. Accessibility standards are met
9. Performance is optimized
10. Tests pass for all components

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
