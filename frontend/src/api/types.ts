export type ApiMessage = {
  id: number;
  role: "user" | "assistant" | "system" | "tool";
  content: string;
  created_at: string;
};

export type SourceCitation = {
  source: string;
  section_title: string;
  document_type: string;
  similarity: number;
};

export type PendingAction = {
  tool: string;
  arguments: Record<string, unknown>;
  summary: string;
};

export type ChatResponseData = {
  conversation_id: number;
  user_message: ApiMessage;
  assistant_message: ApiMessage;
  sources: SourceCitation[];
  grounded_in_knowledge_base: boolean;
  requires_confirmation: boolean;
  confirmation_prompt: string | null;
  pending_action: PendingAction | null;
};

export type ConversationSummary = {
  id: number;
  title: string;
  summary: string;
  created_at: string;
  updated_at: string;
};

export type ConversationDetail = ConversationSummary & {
  messages: ApiMessage[];
  pending_action: PendingAction | null;
};

export type ApiSuccess<T> = {
  success: true;
  data: T;
};

export type ApiError = {
  success: false;
  errors: Record<string, unknown>;
};