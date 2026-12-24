import { useEffect, useRef, type KeyboardEvent } from "react";

type Props = {
  value: string;
  disabled: boolean;
  onChange: (value: string) => void;
  onSend: () => void;
};

const MAX_TEXTAREA_HEIGHT_PX = 160;

export function ChatComposer({ value, disabled, onChange, onSend }: Props) {
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    const element = textareaRef.current;
    if (!element) {
      return;
    }
    element.style.height = "auto";
    const nextHeight = Math.min(element.scrollHeight, MAX_TEXTAREA_HEIGHT_PX);
    element.style.height = `${nextHeight}px`;
  }, [value]);

  const handleKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      if (!disabled && value.trim()) {
        onSend();
      }
    }
  };

  return (
    <div className="border-t border-gray-200 bg-chat-header px-3 py-3 sm:px-4">
      <div className="mx-auto flex max-w-4xl items-end gap-2">
        <div className="min-w-0 flex-1 rounded-2xl bg-white px-4 py-2.5 shadow-sm">
          <textarea
            ref={textareaRef}
            aria-label="Message"
            rows={1}
            value={value}
            disabled={disabled}
            onChange={(event) => onChange(event.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Type a message"
            className="block max-h-40 min-h-[1.5rem] w-full resize-none overflow-x-hidden overflow-y-auto whitespace-pre-wrap break-words bg-transparent text-[15px] leading-relaxed text-chat-outgoing-text placeholder:text-chat-meta focus:outline-none"
          />
        </div>
        <button
          type="button"
          disabled={disabled || !value.trim()}
          onClick={onSend}
          className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-chat-accent text-white shadow-md transition hover:bg-chat-accent-hover active:scale-95 disabled:cursor-not-allowed disabled:opacity-50"
          aria-label="Send message"
        >
          <svg
            className="h-5 w-5"
            fill="currentColor"
            viewBox="0 0 24 24"
            aria-hidden
          >
            <path d="M2.01 21 23 12 2.01 3 2 10l15 2-15 2z" />
          </svg>
        </button>
      </div>
      <p className="mx-auto mt-1.5 hidden max-w-4xl text-center text-[11px] text-chat-meta sm:block">
        Enter to send · Shift+Enter for a new line
      </p>
    </div>
  );
}