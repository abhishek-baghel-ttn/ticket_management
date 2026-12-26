import { Fragment, useCallback, useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  ApiRequestError,
  getAssistantStatus,
  getConversation,
  listConversations,
  sendChatMessage,
} from "../api/client";
import type {
  ApiMessage,
  ConversationSummary,
  SourceCitation,
} from "../api/types";
import {
  clearTokens,
  getUserEmail,
  getUserName,
  setUserName,
} from "../auth/token";
import { ChatComposer } from "../components/ChatComposer";
import { ChatDateSeparator } from "../components/ChatDateSeparator";
import { ChatWelcome, displayNameFromEmail } from "../components/ChatWelcome";
import { ConfirmationBar } from "../components/ConfirmationBar";
import { ConversationSidebar } from "../components/ConversationSidebar";
import { MessageBubble } from "../components/MessageBubble";
import { formatChatDateLabel, isSameChatDay } from "../utils/chatDate";

type MessageMeta = {
  sources?: SourceCitation[];
  grounded?: boolean;
};

function optimisticUserMessage(content: string): ApiMessage {
  return {
    id: -Date.now(),
    role: "user",
    content,
    created_at: new Date().toISOString(),
  };
}

export function ChatPage() {
  const navigate = useNavigate();
  const { conversationId: conversationIdParam } = useParams<{
    conversationId?: string;
  }>();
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
  const [confirmationPrompt, setConfirmationPrompt] = useState<string | null>(
    null,
  );
  const [loadingThread, setLoadingThread] = useState(false);
  const threadEndRef = useRef<HTMLDivElement>(null);
  const activeConversationRef = useRef<number | null>(activeConversationId);

  useEffect(() => {
    activeConversationRef.current = activeConversationId;
  }, [activeConversationId]);
  const email = getUserEmail() ?? "User";
  const [displayName, setDisplayName] = useState(
    () => getUserName() ?? displayNameFromEmail(email),
  );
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
    let cancelled = false;
    const hydrateProfile = async () => {
      try {
        const status = await getAssistantStatus();
        if (cancelled || !status.user_name) {
          return;
        }
        setUserName(status.user_name);
        setDisplayName(status.user_name);
      } catch (err) {
        if (err instanceof ApiRequestError && err.status === 401) {
          clearTokens();
          navigate("/login", { replace: true });
        }
      }
    };
    void hydrateProfile();
    return () => {
      cancelled = true;
    };
  }, [navigate]);

  useEffect(() => {
    threadEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  useEffect(() => {
    if (!conversationIdParam) {
      setActiveConversationId(null);
      setMessages([]);
      setMessageMeta({});
      setConfirmationPrompt(null);
      return;
    }
    const parsed = Number.parseInt(conversationIdParam, 10);
    if (Number.isNaN(parsed)) {
      navigate("/chat", { replace: true });
      return;
    }
    if (parsed === activeConversationId && messages.length > 0) {
      return;
    }
    void loadConversation(parsed);
    // eslint-disable-next-line react-hooks/exhaustive-deps -- load when route id changes
  }, [conversationIdParam]);

  const loadConversation = async (id: number) => {
    setLoadingThread(true);
    setActiveConversationId(id);
    setSidebarOpen(false);
    if (conversationIdParam !== String(id)) {
      navigate(`/chat/${id}`, { replace: false });
    }
    try {
      const detail = await getConversation(id);
      setMessages(detail.messages);
      setMessageMeta({});
      const pending = detail.pending_action;
      setConfirmationPrompt(
        pending?.summary ? pending.summary : null,
      );
    } catch (err) {
      if (err instanceof ApiRequestError && err.status === 401) {
        clearTokens();
        navigate("/login", { replace: true });
        return;
      }
      setToast(err instanceof Error ? err.message : "Could not load chat.");
    } finally {
      setLoadingThread(false);
    }
  };

  const startNewChat = () => {
    setActiveConversationId(null);
    setMessages([]);
    setMessageMeta({});
    setDraft("");
    setConfirmationPrompt(null);
    setSidebarOpen(false);
    navigate("/chat", { replace: true });
  };

  const applyChatResponse = async (
    data: Awaited<ReturnType<typeof sendChatMessage>>,
    replaceOptimisticId: number | undefined,
    requestConversationId: number | null,
  ) => {
    if (activeConversationRef.current !== requestConversationId) {
      await refreshConversations();
      return;
    }
    if (
      requestConversationId !== null
      && data.conversation_id !== requestConversationId
    ) {
      await refreshConversations();
      return;
    }
    if (requestConversationId === null) {
      setActiveConversationId(data.conversation_id);
      activeConversationRef.current = data.conversation_id;
      navigate(`/chat/${data.conversation_id}`, { replace: true });
    }
    setMessages((prev) => {
      const base =
        replaceOptimisticId !== undefined
          ? prev.filter((message) => message.id !== replaceOptimisticId)
          : prev;
      return [...base, data.user_message, data.assistant_message];
    });
    setMessageMeta((prev) => ({
      ...prev,
      [data.assistant_message.id]: {
        sources: data.sources,
        grounded: data.grounded_in_knowledge_base,
      },
    }));
    setConfirmationPrompt(
      data.requires_confirmation && data.confirmation_prompt
        ? data.confirmation_prompt
        : null,
    );
    await refreshConversations();
  };

  const handleSend = async (text?: string) => {
    const content = (text ?? draft).trim();
    if (!content || sending) {
      return;
    }
    setDraft("");
    setSending(true);
    setToast(null);
    const pendingUser = optimisticUserMessage(content);
    const requestConversationId = activeConversationId;
    setMessages((prev) => [...prev, pendingUser]);
    try {
      const data = await sendChatMessage(content, {
        conversationId: requestConversationId,
      });
      await applyChatResponse(data, pendingUser.id, requestConversationId);
    } catch (err) {
      setMessages((prev) => prev.filter((m) => m.id !== pendingUser.id));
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

  const handleConfirmPending = async () => {
    if (sending || !confirmationPrompt) {
      return;
    }
    setSending(true);
    setToast(null);
    const pendingUser = optimisticUserMessage("Confirm");
    const requestConversationId = activeConversationId;
    setMessages((prev) => [...prev, pendingUser]);
    try {
      const data = await sendChatMessage("", {
        conversationId: requestConversationId,
        confirmPending: true,
      });
      await applyChatResponse(data, pendingUser.id, requestConversationId);
    } catch (err) {
      setMessages((prev) => prev.filter((m) => m.id !== pendingUser.id));
      if (err instanceof ApiRequestError && err.status === 401) {
        clearTokens();
        navigate("/login", { replace: true });
        return;
      }
      setToast(err instanceof Error ? err.message : "Could not confirm.");
    } finally {
      setSending(false);
    }
  };

  const handleCancelPending = async () => {
    if (sending || !confirmationPrompt) {
      return;
    }
    setSending(true);
    setToast(null);
    const pendingUser = optimisticUserMessage("Cancel");
    const requestConversationId = activeConversationId;
    setMessages((prev) => [...prev, pendingUser]);
    try {
      const data = await sendChatMessage("", {
        conversationId: requestConversationId,
        cancelPending: true,
      });
      await applyChatResponse(data, pendingUser.id, requestConversationId);
    } catch (err) {
      setMessages((prev) => prev.filter((m) => m.id !== pendingUser.id));
      if (err instanceof ApiRequestError && err.status === 401) {
        clearTokens();
        navigate("/login", { replace: true });
        return;
      }
      setToast(err instanceof Error ? err.message : "Could not cancel.");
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
            navigationDisabled={sending}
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
          <div className="flex items-center gap-3">
            <div className="hidden text-right sm:block">
              <p className="text-sm font-semibold text-chat-outgoing-text">
                {displayName}
              </p>
              <p className="text-xs text-chat-meta">{email}</p>
            </div>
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
            {messages.length === 0 && !sending && !conversationIdParam && (
              <ChatWelcome
                displayName={displayName}
                onSuggestionClick={(text) => void handleSend(text)}
              />
            )}

            {loadingThread && messages.length === 0 && conversationIdParam && (
              <div className="py-16 text-center text-sm text-chat-meta">
                Loading conversation…
              </div>
            )}

            {messages.map((message, index) => {
              const meta = messageMeta[message.id];
              const previous = index > 0 ? messages[index - 1] : null;
              const showDate =
                !previous ||
                !isSameChatDay(previous.created_at, message.created_at);
              return (
                <Fragment key={message.id}>
                  {showDate && (
                    <ChatDateSeparator
                      label={formatChatDateLabel(message.created_at)}
                    />
                  )}
                  <MessageBubble
                    message={message}
                    userInitial={displayName}
                    sources={meta?.sources}
                    grounded={
                      message.role === "assistant" ? meta?.grounded : undefined
                    }
                  />
                </Fragment>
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

        {confirmationPrompt && (
          <ConfirmationBar
            prompt={confirmationPrompt}
            disabled={sending}
            onConfirm={() => void handleConfirmPending()}
            onCancel={() => void handleCancelPending()}
          />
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