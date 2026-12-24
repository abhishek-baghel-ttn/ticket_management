type ChatWelcomeProps = {
  displayName: string;
  onSuggestionClick: (text: string) => void;
};

const SUGGESTIONS = [
  "What is your ticket resolution or SLA policy?",
  "My issue is affecting all users. What priority should I select?",
  "How many open tickets do I have?",
];

function timeGreeting(): string {
  const hour = new Date().getHours();
  if (hour < 12) {
    return "Good morning";
  }
  if (hour < 17) {
    return "Good afternoon";
  }
  return "Good evening";
}

export function ChatWelcome({ displayName, onSuggestionClick }: ChatWelcomeProps) {
  return (
    <div className="flex w-full flex-col items-center justify-center px-4 py-12 sm:py-20">
      <div className="relative mb-8">
        <div
          className="absolute -inset-3 rounded-full bg-gradient-to-br from-primary-400/30 via-primary-200/20 to-transparent blur-md"
          aria-hidden
        />
        <div className="relative flex h-[4.5rem] w-[4.5rem] items-center justify-center rounded-full bg-gradient-to-br from-primary-500 to-primary-700 text-2xl font-bold text-white shadow-lg ring-4 ring-white/90">
          AI
        </div>
      </div>

      <div className="chat-welcome-card w-full max-w-2xl rounded-3xl border border-primary-100/80 bg-gradient-to-br from-white via-primary-50/50 to-primary-100/40 px-8 py-7 text-left shadow-[0_8px_30px_rgba(37,99,235,0.08)] sm:px-10 sm:py-8">
        <p className="bg-gradient-to-r from-primary-800 to-primary-600 bg-clip-text text-xl font-semibold text-transparent sm:text-2xl">
          {timeGreeting()}, {displayName}
        </p>
        <p className="mt-4 max-w-none text-[15px] leading-relaxed text-chat-meta sm:text-base">
          I&apos;m your AI support assistant. I can help you with{" "}
          <span className="font-medium text-chat-outgoing-text">
            policies, SLAs, priorities, and how-tos
          </span>{" "}
          from our knowledge base, and with{" "}
          <span className="font-medium text-chat-outgoing-text">
            your tickets
          </span>{" "}
          — search, check status, create, comment, or change status (with your
          confirmation before anything is updated).
        </p>
        <p className="mt-3 text-sm text-chat-meta">
          If something isn&apos;t in the knowledge base, I&apos;ll say so
          instead of guessing.
        </p>
      </div>

      <p className="mt-10 text-sm font-semibold tracking-wide text-primary-700/90">
        Try asking
      </p>
      <div className="mt-4 grid w-full max-w-2xl grid-cols-1 gap-3 sm:grid-cols-2">
        {SUGGESTIONS.map((suggestion, index) => (
          <button
            key={suggestion}
            type="button"
            onClick={() => onSuggestionClick(suggestion)}
            className={`rounded-2xl border border-white/90 bg-gradient-to-br from-white to-primary-50/90 px-5 py-3.5 text-left text-sm leading-snug text-chat-outgoing-text shadow-sm transition hover:border-primary-300 hover:from-primary-50 hover:to-white hover:shadow-md sm:text-[15px] ${
              index === SUGGESTIONS.length - 1
                ? "sm:col-span-2 sm:mx-auto sm:max-w-xl"
                : ""
            }`}
          >
            {suggestion}
          </button>
        ))}
      </div>
    </div>
  );
}

export function displayNameFromEmail(email: string): string {
  const local = email.split("@")[0] ?? "there";
  return local
    .replace(/[._+-]/g, " ")
    .split(/\s+/)
    .filter(Boolean)
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1).toLowerCase())
    .join(" ");
}