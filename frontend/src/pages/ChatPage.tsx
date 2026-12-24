import { useCallback, useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  ApiRequestError,
  getConversation,
  listConversations,
  sendChatMessage,
} from "../api/client";
import type {
  ApiMessage,
  ConversationSummary,
  SourceCitation,
} from "../api/types";
import { clearTokens, getUserEmail } from "../auth/token";
import { ChatComposer } from "../components/ChatComposer";
import { ConversationSidebar } from "../components/ConversationSidebar";
import { MessageBubble } from "../components/MessageBubble";

type MessageMeta = {
  sources?: SourceCitation[];
  grounded?: boolean;
};

const SUGGESTIONS = [
  "What is your ticket resolution or SLA policy?",
  "My issue is affecting all users. What priority should I select?",
  "What is the refund policy for Amazon?",
];

export function ChatPage() {
  const navigate = useNavigate();
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<number | null>(
    null,
  );
  const [messages, setMessages] = useState<ApiMessage[]>([]);
  const [messageMeta, setMessageMeta] = useState<Record<number, MessageMeta>>(
    {},
  );
  const [draft, setDraft] = useState("");
  const [sending, setSending] = useState(false);
  const [toast, setToast] = useState<string | null>(null);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const threadEndRef = useRef<HTMLDivElement>(null);
  const email = getUserEmail() ?? "User";
  const ticketsUrl =
    import.meta.env.VITE_TICKETS_APP_URL ?? "http://localhost:8002/dashboard/";

  const refreshConversations = useCallback(async () => {
    try {
      const list = await listConversations();
      setConversations(list);
    } catch (err) {
      if (err instanceof ApiRequestError && err.status === 401) {
        clearTokens();
        navigate("/login", { replace: true });
      }
    }
  }, [navigate]);

  useEffect(() => {
    void refreshConversations();
  }, [refreshConversations]);

  useEffect(() => {
    threadEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  const loadConversation = async (id: number) => {
    setActiveConversationId(id);
    setSidebarOpen(false);
    try {
      const detail = await getConversation(id);
      setMessages(detail.messages);
      setMessageMeta({});
    } catch (err) {
      if (err instanceof ApiRequestError && err.status === 401) {
        clearTokens();
        navigate("/login", { replace: true });
        return;
      }
      setToast(err instanceof Error ? err.message : "Could not load chat.");
    }
  };

  const startNewChat = () => {
    setActiveConversationId(null);
    setMessages([]);
    setMessageMeta({});
    setDraft("");
    setSidebarOpen(false);
  };

  const handleSend = async (text?: string) => {
    const content = (text ?? draft).trim();
    if (!content || sending) {
      return;
    }
    setDraft("");
    setSending(true);
    setToast(null);
    try {
      const data = await sendChatMessage(content, activeConversationId);
      if (activeConversationId === null) {
        setActiveConversationId(data.conversation_id);
      }
      setMessages((prev) => [
        ...prev,
        data.user_message,
        data.assistant_message,
      ]);
      setMessageMeta((prev) => ({
        ...prev,
        [data.assistant_message.id]: {
          sources: data.sources,
          grounded: data.grounded_in_knowledge_base,
        },
      }));
      await refreshConversations();
    } catch (err) {
      if (err instanceof ApiRequestError) {
        if (err.status === 401) {
          clearTokens();
          navigate("/login", { replace: true });
          return;
        }
        setToast(err.message);
      } else {
        setToast("Something went wrong. Please try again.");
      }
      setDraft(content);
    } finally {
      setSending(false);
    }
  };

  const logout = () => {
    clearTokens();
    navigate("/login", { replace: true });
  };

  return (
    <div className="flex h-screen max-h-[100dvh] flex-col md:flex-row">
      <div
        className={`${
          sidebarOpen ? "fixed inset-0 z-30 md:static md:inset-auto" : "hidden md:flex"
        } md:h-full`}
      >
        {sidebarOpen && (
          <button
            type="button"
            className="absolute inset-0 bg-black/30 md:hidden"
            aria-label="Close sidebar"
            onClick={() => setSidebarOpen(false)}
          />
        )}
        <div className="relative z-10 h-full w-[min(100%,24rem)]">
          <ConversationSidebar
            conversations={conversations}
            activeId={activeConversationId}
            onSelect={(id) => void loadConversation(id)}
            onNewChat={startNewChat}
          />
        </div>
      </div>

      <section className="flex min-h-0 flex-1 flex-col">
        <header className="flex items-center justify-between gap-2 border-b border-gray-200 bg-chat-header px-3 py-2.5 sm:px-4">
          <div className="flex items-center gap-2">
            <button
              type="button"
              className="rounded-lg p-2 text-chat-meta hover:bg-white md:hidden"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open chats"
            >
              <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
              </svg>
            </button>
            <a
              href={ticketsUrl}
              className="rounded-lg px-2 py-1 text-sm font-medium text-chat-accent hover:bg-white"
            >
              ← Tickets
            </a>
            <h1 className="text-base font-semibold text-chat-outgoing-text">
              Support Assistant
            </h1>
          </div>
          <div className="flex items-center gap-2">
            <span className="hidden text-sm text-chat-meta sm:inline">{email}</span>
            <button
              type="button"
              onClick={logout}
              className="rounded-lg border border-gray-300 bg-white px-3 py-1.5 text-sm text-gray-700 hover:bg-gray-50"
            >
              Logout
            </button>
          </div>
        </header>

        <div
          className="chat-wallpaper flex-1 overflow-y-auto px-3 py-4 sm:px-6"
          aria-live="polite"
        >
          <div className="mx-auto flex max-w-3xl flex-col gap-3">
            {messages.length === 0 && !sending && (
              <div className="flex flex-col items-center justify-center py-16 text-center">
                <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-chat-accent text-2xl font-bold text-white shadow-lg">
                  AI
                </div>
                <p className="text-lg font-medium text-chat-outgoing-text">
                  Ask about policies & how-tos
                </p>
                <p className="mt-1 max-w-sm text-sm text-chat-meta">
                  Answers are grounded in the support knowledge base when
                  possible.
                </p>
                <div className="mt-6 flex flex-wrap justify-center gap-2">
                  {SUGGESTIONS.map((suggestion) => (
                    <button
                      key={suggestion}
                      type="button"
                      onClick={() => void handleSend(suggestion)}
                      className="rounded-full border border-white bg-white/90 px-4 py-2 text-sm text-chat-outgoing-text shadow-sm transition hover:border-chat-accent hover:text-primary-800"
                    >
                      {suggestion}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {messages.map((message) => {
              const meta = messageMeta[message.id];
              return (
                <MessageBubble
                  key={message.id}
                  message={message}
                  sources={meta?.sources}
                  grounded={
                    message.role === "assistant" ? meta?.grounded : undefined
                  }
                />
              );
            })}

            {sending && (
              <div className="flex gap-2 animate-fade-up">
                <div className="flex h-9 w-9 items-center justify-center rounded-full bg-chat-accent text-xs font-bold text-white">
                  AI
                </div>
                <div className="rounded-2xl rounded-bl-sm bg-white px-4 py-3 shadow-bubble">
                  <span className="inline-flex gap-1">
                    <span className="h-2 w-2 animate-bounce rounded-full bg-chat-meta" />
                    <span className="h-2 w-2 animate-bounce rounded-full bg-chat-meta [animation-delay:0.15s]" />
                    <span className="h-2 w-2 animate-bounce rounded-full bg-chat-meta [animation-delay:0.3s]" />
                  </span>
                </div>
              </div>
            )}
            <div ref={threadEndRef} />
          </div>
        </div>

        {toast && (
          <div className="bg-red-50 px-4 py-2 text-center text-sm text-red-700">
            {toast}
          </div>
        )}

        <ChatComposer
          value={draft}
          disabled={sending}
          onChange={setDraft}
          onSend={() => void handleSend()}
        />
      </section>
    </div>
  );
}