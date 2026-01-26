export type Priority = "low" | "medium" | "high";
export type Category = "work" | "personal" | "home" | "health" | "shopping" | "others";

export interface Task {
  id: string;
  user_id: string;
  title: string;
  description?: string;
  completed: boolean;
  priority: Priority;
  category: Category;
  due_date?: string;
  created_at: string;
  updated_at: string;
}

export interface TaskFormData {
  title: string;
  description?: string;
  priority?: Priority;
  category?: Category;
  due_date?: string;
}

export interface TaskFilters {
  completed?: boolean;
  priority?: Priority;
  category?: Category;
  search?: string;
  sort?: "due_date" | "created_at" | "priority" | "title";
  order?: "asc" | "desc";
}

export type TaskFilter = "all" | "active" | "completed";

export interface Toast {
  id: string;
  type: "success" | "error" | "warning" | "info";
  title: string;
  message?: string;
}

// Chat Types
export type MessageRole = 'user' | 'assistant' | 'system' | 'tool';

export interface ChatMessage {
  id?: string;
  role: MessageRole;
  content: string;
  createdAt: Date;
  toolCalls?: ToolCall[];
  toolResults?: ToolResult[];
}

export interface ToolCall {
  id: string;
  name: string;
  arguments: Record<string, any>;
}

export interface ToolResult {
  toolCallId: string;
  result: any;
}

export interface ChatRequest {
  message: string;
  conversation_id?: number;
}

export interface ChatResponse {
  conversation_id?: number;
  response: string;
  tool_calls?: any[];
}

