type Props = {
  label: string;
};

export function ChatDateSeparator({ label }: Props) {
  return (
    <div
      className="flex justify-center py-2 animate-fade-up"
      role="separator"
      aria-label={label}
    >
      <span className="rounded-full border border-gray-200/80 bg-white/90 px-3 py-1 text-[11px] font-medium text-chat-meta shadow-sm backdrop-blur-sm">
        {label}
      </span>
    </div>
  );
}