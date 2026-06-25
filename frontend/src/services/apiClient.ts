const DEFAULT_API_BASE_URL = "http://127.0.0.1:8000";
const AUTH_STORAGE_KEY = "taskflow_token";

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

function getApiBaseUrl(): string {
  return import.meta.env.VITE_API_BASE_URL ?? DEFAULT_API_BASE_URL;
}

async function readErrorMessage(response: Response): Promise<string> {
  try {
    const payload = (await response.json()) as { detail?: string };
    if (payload.detail) {
      return payload.detail;
    }
  } catch {
    // Ignore JSON parsing failures and fall back to a generic message.
  }

  return `Request failed with status ${response.status}`;
}

export async function requestJson<T>(
  path: string,
  options: RequestInit = {},
  token?: string | null,
): Promise<T> {
  const headers = new Headers(options.headers);

  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  // if (options.body && !(options.body instanceof FormData)) {
  //   headers.set("Content-Type", "application/json");
  // }

  if (options.body && !(options.body instanceof FormData)) {
    if (!(options.body instanceof URLSearchParams)) {
      headers.set("Content-Type", "application/json");
    }
  }

  const response = await fetch(`${getApiBaseUrl()}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    throw new ApiError(await readErrorMessage(response), response.status);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export function getStoredToken(): string | null {
  return localStorage.getItem(AUTH_STORAGE_KEY);
}

export function saveStoredToken(token: string): void {
  localStorage.setItem(AUTH_STORAGE_KEY, token);
}

export function clearStoredToken(): void {
  localStorage.removeItem(AUTH_STORAGE_KEY);
}