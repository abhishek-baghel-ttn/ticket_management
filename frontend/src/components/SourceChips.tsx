import type { SourceCitation } from "../api/types";

type Props = {
  sources: SourceCitation[];
};

export function SourceChips({ sources }: Props) {
  if (sources.length === 0) {
    return null;
  }
  return (
    <div className="mt-2 flex flex-wrap gap-1.5">
      {sources.map((source) => (
        <span
          key={`${source.source}-${source.similarity}`}
          title={source.section_title}
          className="rounded-full bg-chat-accent-muted px-2 py-0.5 text-[11px] font-medium text-primary-800"
        >
          {source.source}
        </span>
      ))}
    </div>
  );
}