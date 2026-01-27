import { Task, TaskFormData, TaskFilters, ChatRequest, ChatResponse } from '@/types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL;

class ApiError extends Error {
  constructor(
    message: string,
    public statusCode?: number,
    public detail?: string
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

async function handleResponse<T>(response: Response): Promise<T> {
  const text = await response.text();

  if (!response.ok) {
    console.error("BACKEND ERROR in handleResponse:", text);
    let errorDetail: string;
    try {
      const error = JSON.parse(text);
      errorDetail = error.detail || error.message || response.statusText;
    } catch {
      errorDetail = text || response.statusText;
    }
    throw new ApiError(`API Error: ${response.status}`, response.status, errorDetail);
  }

  try {
    return text ? JSON.parse(text) : ({} as T);
  } catch {
    return {} as T;
  }
}

function getAuthHeaders() {
  const token = typeof window !== 'undefined' ? localStorage.getItem('token') : null;
  return token ? { Authorization: `Bearer ${token}` } : {};
}

function getApiBaseUrl(): string {
  const url = process.env.NEXT_PUBLIC_API_URL;
  if (!url) {
    throw new Error('NEXT_PUBLIC_API_URL environment variable is not set');
  }
  return url;
}

export const taskApi = {
  async list(filters?: TaskFilters): Promise<Task[]> {
    const params = new URLSearchParams();
    if (filters?.completed !== undefined) params.append('completed', filters.completed.toString());
    if (filters?.priority) params.append('priority', filters.priority);
    if (filters?.category) params.append('category', filters.category);
    if (filters?.sort) params.append('sort_by', filters.sort);
    if (filters?.order) params.append('sort_order', filters.order);

    const response = await fetch(`${getApiBaseUrl()}/api/tasks?${params}`, {
      headers: {
        'Content-Type': 'application/json',
        ...getAuthHeaders(),
      },
    });
    return handleResponse<Task[]>(response);
  },

  async get(taskId: string): Promise<Task> {
    const response = await fetch(`${getApiBaseUrl()}/api/tasks/${taskId}`, {
      headers: {
        'Content-Type': 'application/json',
        ...getAuthHeaders(),
      },
    });
    return handleResponse<Task>(response);
  },

  async create(data: TaskFormData): Promise<Task> {
    const response = await fetch(`${getApiBaseUrl()}/api/tasks`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...getAuthHeaders(),
      },
      body: JSON.stringify(data),
    });
    return handleResponse<Task>(response);
  },

  async update(taskId: string, data: Partial<TaskFormData>): Promise<Task> {
    const response = await fetch(`${getApiBaseUrl()}/api/tasks/${taskId}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        ...getAuthHeaders(),
      },
      body: JSON.stringify(data),
    });
    return handleResponse<Task>(response);
  },

  async delete(taskId: string): Promise<void> {
    const response = await fetch(`${getApiBaseUrl()}/api/tasks/${taskId}`, {
      method: 'DELETE',
      headers: {
        'Content-Type': 'application/json',
        ...getAuthHeaders(),
      },
    });
    await handleResponse<void>(response);
  },

  async toggleComplete(taskId: string, completed: boolean): Promise<Task> {
    const response = await fetch(`${getApiBaseUrl()}/api/tasks/${taskId}/complete`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
        ...getAuthHeaders(),
      },
    });
    return handleResponse<Task>(response);
  },
};

export const chatApi = {
  async sendMessage(userId: string, data: ChatRequest): Promise<ChatResponse> {
    const response = await fetch(`${getApiBaseUrl()}/api/${userId}/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...getAuthHeaders(),
      },
      body: JSON.stringify(data),
    });
    return handleResponse<ChatResponse>(response);
  },
};

export const authApi = {
  async getUser(): Promise<any> {
    const response = await fetch(`${getApiBaseUrl()}/api/auth/user`, {
      headers: { ...getAuthHeaders() },
    });
    return handleResponse(response);
  },
  async updateProfile(data: any): Promise<any> {
    const response = await fetch(`${getApiBaseUrl()}/api/auth/profile`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
        ...getAuthHeaders(),
      },
      body: JSON.stringify(data),
    });
    return handleResponse(response);
  },
};

export const apiHealthCheck = async (): Promise<{ status: string }> => {
  const response = await fetch(`${getApiBaseUrl()}/health`);
  return handleResponse<{ status: string }>(response);
};

export { ApiError };
