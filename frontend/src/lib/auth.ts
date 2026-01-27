const API_URL = process.env.NEXT_PUBLIC_API_URL;

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: {
    id: string;
    email: string;
    name?: string;
  };
}

export interface SignInCredentials {
  email: string;
  password: string;
}

export interface SignUpCredentials {
  email: string;
  password: string;
  name?: string;
}

export class AuthError extends Error {
  constructor(
    message: string,
    public statusCode?: number,
    public detail?: string
  ) {
    super(message);
    this.name = 'AuthError';
  }
}

async function handleResponse<T>(response: Response): Promise<T> {
  const text = await response.text();

  try {
    return text ? JSON.parse(text) : ({} as T);
  } catch {
    return {} as T;
  }
}

function getApiUrl(): string {
  const url = process.env.NEXT_PUBLIC_API_URL;
  if (!url) {
    throw new Error('NEXT_PUBLIC_API_URL environment variable is not set');
  }
  return url;
}

// Token storage helpers
function setToken(token: string) {
  localStorage.setItem('auth_token', token);
}

function getToken(): string | null {
  return localStorage.getItem('auth_token');
}

function clearToken() {
  localStorage.removeItem('auth_token');
}

export const authApi = {
  // Sign in
  async signIn(credentials: SignInCredentials): Promise<AuthResponse> {
    const response = await fetch(`${getApiUrl()}/api/auth/signin`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(credentials),
    });

    if (!response.ok) {
      const errorData = await response.text();
      let errorMessage = errorData;

      // Try to parse as JSON to get the detail field
      try {
        const parsed = JSON.parse(errorData);
        errorMessage = parsed.detail || errorData;
      } catch {
        // If parsing fails, use the raw text
        errorMessage = errorData;
      }

      console.error("BACKEND ERROR:", errorData);
      throw new AuthError(errorMessage, response.status, errorMessage);
    }

    const data = await handleResponse<AuthResponse>(response);
    setToken(data.access_token);
    return data;
  },

  // Sign up
  async signUp(credentials: SignUpCredentials): Promise<AuthResponse> {
    const response = await fetch(`${getApiUrl()}/api/auth/signup`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(credentials),
    });

    if (!response.ok) {
      const errorData = await response.text();
      let errorMessage = errorData;

      // Try to parse as JSON to get the detail field
      try {
        const parsed = JSON.parse(errorData);
        errorMessage = parsed.detail || errorData;
      } catch {
        // If parsing fails, use the raw text
        errorMessage = errorData;
      }

      console.error("BACKEND ERROR:", errorData);
      throw new AuthError(errorMessage, response.status, errorMessage);
    }

    const data = await handleResponse<AuthResponse>(response);
    setToken(data.access_token);
    return data;
  },

  // Sign out
  async signOut(): Promise<void> {
    clearToken();
  },

  // Get current token
  getToken(): string | null {
    return getToken();
  },

  // Check if authenticated
  isAuthenticated(): boolean {
    return getToken() !== null;
  },
};

