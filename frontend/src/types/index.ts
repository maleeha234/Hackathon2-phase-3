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
