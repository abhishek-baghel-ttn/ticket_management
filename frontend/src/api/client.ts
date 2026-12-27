import {
  clearTokens,
  ensureValidAccessToken,
  getAccessToken,
  refreshAccessToken,
} from "../auth/token";
import type {
  ApiError,
  ApiSuccess,
  ChatResponseData,
  ConversationDetail,
  ConversationSummary,
} from "./types";

const API_BASE = import.meta.env.VITE_API_URL?.replace(/\/$/, "") ?? "";

export const SESSION_EXPIRED_DETAIL = "Session expired. Please sign in again.";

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

async function parseResponseBody<T>(
  response: Response,
): Promise<ApiSuccess<T> | ApiError | null> {
  const text = await response.text();
  if (!text) {
    return null;
  }
  return JSON.parse(text) as ApiSuccess<T> | ApiError;
}

function throwApiError(
  response: Response,
  body: ApiSuccess<unknown> | ApiError | null,
): never {
  const errors =
    body && "errors" in body
      ? body.errors
      : { detail: response.statusText || SESSION_EXPIRED_DETAIL };
  throw new ApiRequestError(response.status, errors as Record<string, unknown>);
}

async function request<T>(
  path: string,
  options: RequestInit = {},
  retryOnUnauthorized = true,
): Promise<T> {
  await ensureValidAccessToken();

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

  if (response.status === 401 && retryOnUnauthorized) {
    const newAccess = await refreshAccessToken();
    if (newAccess) {
      return request<T>(path, options, false);
    }
    clearTokens();
    throw new ApiRequestError(401, { detail: SESSION_EXPIRED_DETAIL });
  }

  const body = await parseResponseBody<T>(response);

  if (!response.ok || !body || body.success === false) {
    throwApiError(response, body);
  }

  return body.data;
}

export type LoginResponse = {
  access: string;
  refresh: string;
  name?: string;
  email?: string;
};

export async function login(
  email: string,
  password: string,
): Promise<LoginResponse> {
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
  return response.json() as Promise<LoginResponse>;
}

export type ChatSendOptions = {
  conversationId?: number | null;
  confirmPending?: boolean;
  cancelPending?: boolean;
};

export function sendChatMessage(
  message: string,
  options: ChatSendOptions = {},
): Promise<ChatResponseData> {
  const { conversationId = null, confirmPending = false, cancelPending = false } =
    options;
  return request<ChatResponseData>("/assistant/chat/", {
    method: "POST",
    body: JSON.stringify({
      message,
      conversation_id: conversationId,
      confirm_pending: confirmPending,
      cancel_pending: cancelPending,
    }),
  });
}

export function listConversations(): Promise<ConversationSummary[]> {
  return request<ConversationSummary[]>("/assistant/conversations/");
}

export type AssistantStatusData = {
  status: string;
  user_email: string;
  user_name: string;
};

export function getAssistantStatus(): Promise<AssistantStatusData> {
  return request<AssistantStatusData>("/assistant/status/");
}

export function getConversation(id: number): Promise<ConversationDetail> {
  return request<ConversationDetail>(`/assistant/conversations/${id}/`);
}