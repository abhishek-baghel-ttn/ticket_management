import { getAccessToken } from "../auth/token";
import type {
  ApiError,
  ApiSuccess,
  ChatResponseData,
  ConversationDetail,
  ConversationSummary,
} from "./types";

const API_BASE = import.meta.env.VITE_API_URL?.replace(/\/$/, "") ?? "";

export class ApiRequestError extends Error {
  status: number;
  errors: Record<string, unknown>;

  constructor(status: number, errors: Record<string, unknown>) {
    const detail = errors.detail;
    const message =
      typeof detail === "string"
        ? detail
        : `Request failed with status ${status}`;
    super(message);
    this.status = status;
    this.errors = errors;
  }
}

async function request<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const headers = new Headers(options.headers);
  headers.set("Content-Type", "application/json");
  const token = getAccessToken();
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  let body: ApiSuccess<T> | ApiError | null = null;
  const text = await response.text();
  if (text) {
    body = JSON.parse(text) as ApiSuccess<T> | ApiError;
  }

  if (!response.ok || !body || body.success === false) {
    const errors =
      body && "errors" in body ? body.errors : { detail: response.statusText };
    throw new ApiRequestError(response.status, errors as Record<string, unknown>);
  }

  return body.data;
}

export async function login(
  email: string,
  password: string,
): Promise<{ access: string; refresh: string }> {
  const response = await fetch(`${API_BASE}/auth/token/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!response.ok) {
    throw new ApiRequestError(response.status, {
      detail: "Invalid email or password.",
    });
  }
  return response.json() as Promise<{ access: string; refresh: string }>;
}

export function sendChatMessage(
  message: string,
  conversationId?: number | null,
): Promise<ChatResponseData> {
  return request<ChatResponseData>("/assistant/chat/", {
    method: "POST",
    body: JSON.stringify({
      message,
      conversation_id: conversationId ?? null,
    }),
  });
}

export function listConversations(): Promise<ConversationSummary[]> {
  return request<ConversationSummary[]>("/assistant/conversations/");
}

export function getConversation(id: number): Promise<ConversationDetail> {
  return request<ConversationDetail>(`/assistant/conversations/${id}/`);
}