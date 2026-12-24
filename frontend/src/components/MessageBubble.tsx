import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { ApiMessage, SourceCitation } from "../api/types";
import { ResponseSourceToggle } from "./ResponseSourceToggle";

type Props = {
  message: ApiMessage;
  sources?: SourceCitation[];
  grounded?: boolean;
  userInitial?: string;
};

function formatTime(iso: string): string {
  return new Date(iso).toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function MessageBubble({
  message,
  sources = [],
  grounded,
  userInitial = "U",
}: Props) {
  const isUser = message.role === "user";
  const initial = userInitial.charAt(0).toUpperCase() || "U";

  if (isUser) {
    return (
      <div className="flex justify-end gap-2 animate-fade-up">
        <div className="max-w-[85%] rounded-2xl rounded-br-sm bg-chat-outgoing px-3 py-2 shadow-bubble md:max-w-[65%]">
          <p className="whitespace-pre-wrap break-words text-[15px] leading-relaxed text-chat-outgoing-text">
            {message.content}
          </p>
          <p className="mt-1 text-right text-[11px] text-chat-meta">
            {formatTime(message.created_at)}
          </p>
        </div>
        <div
          className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-primary-700 text-xs font-bold text-white shadow-sm"
          aria-hidden
        >
          {initial}
        </div>
      </div>
    );
  }

  return (
    <div className="flex gap-2 animate-fade-up">
      <div
        className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-chat-accent text-xs font-bold text-white shadow-sm"
        aria-hidden
      >
        AI
      </div>
      <div className="max-w-[85%] md:max-w-[65%]">
        <div
          className={`rounded-2xl rounded-bl-sm bg-chat-incoming px-3 py-2 shadow-bubble ${
            grounded === false ? "border border-amber-200 bg-chat-warn" : ""
          }`}
        >
          <div className="prose prose-sm max-w-none text-[15px] leading-relaxed text-chat-outgoing-text prose-p:my-1 prose-ul:my-1 prose-li:my-0">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {message.content}
            </ReactMarkdown>
          </div>
          <ResponseSourceToggle grounded={grounded} sources={sources} />
          <p className="mt-1 text-right text-[11px] text-chat-meta">
            {formatTime(message.created_at)}
          </p>
        </div>
      </div>
    </div>
  );
}