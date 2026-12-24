import { useId, useState } from "react";
import type { SourceCitation } from "../api/types";
import { SourceChips } from "./SourceChips";

type Props = {
  grounded?: boolean;
  sources?: SourceCitation[];
};

export function ResponseSourceToggle({ grounded, sources = [] }: Props) {
  const [open, setOpen] = useState(false);
  const panelId = useId();

  if (grounded === undefined && sources.length === 0) {
    return null;
  }

  return (
    <div className="mt-2 border-t border-gray-100 pt-2">
      <button
        type="button"
        onClick={() => setOpen((prev) => !prev)}
        className="flex w-full items-center gap-2 rounded-lg px-1 py-1 text-left text-[12px] font-medium text-primary-700 transition hover:bg-primary-50"
        aria-expanded={open}
        aria-controls={panelId}
      >
        <svg
          className="h-4 w-4 shrink-0 text-chat-accent"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          aria-hidden
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"
          />
        </svg>
        <span>Source of Response</span>
        <svg
          className={`ml-auto h-3.5 w-3.5 text-chat-meta transition ${open ? "rotate-180" : ""}`}
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          aria-hidden
        >
          <path strokeLinecap="round" strokeLinejoin="round" d="M19 9l-7 7-7-7" />
        </svg>
      </button>
      {open && (
        <div
          id={panelId}
          className="mt-2 rounded-lg bg-gray-50/90 px-3 py-2 text-[12px] text-chat-outgoing-text"
        >
          {grounded === true && (
            <p className="font-medium text-primary-800">
              Grounded in the support knowledge base
            </p>
          )}
          {grounded === false && (
            <p className="font-medium text-amber-900">
              Not grounded in the knowledge base
            </p>
          )}
          {grounded === false && sources.length === 0 && (
            <p className="mt-1 text-chat-meta">
              This answer used live ticket data or general assistant logic, not
              retrieved policy documents.
            </p>
          )}
          {sources.length > 0 && (
            <>
              <p className="mt-1 text-chat-meta">Referenced documents:</p>
              <SourceChips sources={sources} />
              <ul className="mt-2 space-y-1 text-chat-meta">
                {sources.map((source) => (
                  <li key={`${source.source}-${source.section_title}`}>
                    <span className="font-medium text-primary-800">
                      {source.source}
                    </span>
                    {source.section_title ? ` — ${source.section_title}` : null}
                  </li>
                ))}
              </ul>
            </>
          )}
        </div>
      )}
    </div>
  );
}