import type { ConversationSummary } from "../api/types";

type Props = {
  conversations: ConversationSummary[];
  activeId: number | null;
  onSelect: (id: number) => void;
  onNewChat: () => void;
  navigationDisabled?: boolean;
};

function formatPreview(iso: string): string {
  const date = new Date(iso);
  return date.toLocaleDateString([], { month: "short", day: "numeric" });
}

export function ConversationSidebar({
  conversations,
  activeId,
  onSelect,
  onNewChat,
  navigationDisabled = false,
}: Props) {
  return (
    <aside className="flex h-full w-full flex-col border-r border-gray-200 bg-chat-sidebar md:w-96">
      <div className="flex items-center justify-between bg-chat-header px-4 py-3">
        <h2 className="text-lg font-semibold text-chat-outgoing-text">Chats</h2>
        <button
          type="button"
          onClick={onNewChat}
          disabled={navigationDisabled}
          className="rounded-full bg-chat-accent px-4 py-1.5 text-sm font-semibold text-white shadow-sm transition hover:bg-chat-accent-hover active:scale-95 disabled:cursor-not-allowed disabled:opacity-50"
        >
          New chat
        </button>
      </div>
      <ul className="flex-1 overflow-y-auto">
        {conversations.length === 0 && (
          <li className="px-4 py-8 text-center text-sm text-chat-meta">
            No conversations yet. Start a new chat.
          </li>
        )}
        {conversations.map((conversation) => {
          const selected = conversation.id === activeId;
          return (
            <li key={conversation.id}>
              <button
                type="button"
                disabled={navigationDisabled}
                onClick={() => onSelect(conversation.id)}
                className={`flex w-full gap-3 border-b border-gray-100 px-4 py-3 text-left transition hover:bg-chat-sidebar-hover disabled:cursor-not-allowed disabled:opacity-50 ${
                  selected
                    ? "border-l-4 border-l-chat-accent bg-chat-sidebar-hover"
                    : "border-l-4 border-l-transparent"
                }`}
              >
                <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-chat-accent-muted text-sm font-semibold text-primary-800">
                  {(conversation.title.slice(0, 1) || "C").toUpperCase()}
                </div>
                <div className="min-w-0 flex-1">
                  <div className="flex items-baseline justify-between gap-2">
                    <p className="truncate font-medium text-chat-outgoing-text">
                      {conversation.title || "New conversation"}
                    </p>
                    <span className="shrink-0 text-[11px] text-chat-meta">
                      {formatPreview(conversation.updated_at)}
                    </span>
                  </div>
                  <p className="truncate text-sm text-chat-meta">
                    {conversation.summary || "Tap to open"}
                  </p>
                </div>
              </button>
            </li>
          );
        })}
      </ul>
    </aside>
  );
}