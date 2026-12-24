type ConfirmationBarProps = {
  prompt: string;
  disabled?: boolean;
  onConfirm: () => void;
  onCancel: () => void;
};

export function ConfirmationBar({
  prompt,
  disabled = false,
  onConfirm,
  onCancel,
}: ConfirmationBarProps) {
  return (
    <div className="border-t border-chat-border bg-white px-4 py-3 shadow-[0_-4px_12px_rgba(15,23,42,0.06)]">
      <p className="mb-2 text-sm text-slate-700">{prompt}</p>
      <div className="flex flex-wrap gap-2">
        <button
          type="button"
          disabled={disabled}
          onClick={onConfirm}
          className="rounded-full bg-chat-accent px-4 py-1.5 text-sm font-semibold text-white transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
        >
          Confirm
        </button>
        <button
          type="button"
          disabled={disabled}
          onClick={onCancel}
          className="rounded-full border border-slate-300 bg-white px-4 py-1.5 text-sm font-medium text-slate-700 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-50"
        >
          Cancel
        </button>
      </div>
    </div>
  );
}