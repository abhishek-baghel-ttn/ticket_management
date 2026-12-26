/** Calendar-day helpers for chat message grouping. */

function startOfLocalDay(date: Date): Date {
  const copy = new Date(date);
  copy.setHours(0, 0, 0, 0);
  return copy;
}

function longDate(date: Date): string {
  return date.toLocaleDateString(undefined, {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

export function isSameChatDay(isoA: string, isoB: string): boolean {
  const a = new Date(isoA);
  const b = new Date(isoB);
  return (
    a.getFullYear() === b.getFullYear() &&
    a.getMonth() === b.getMonth() &&
    a.getDate() === b.getDate()
  );
}

/** e.g. "Today, 25 December 2026" or "24 December 2025" */
export function formatChatDateLabel(iso: string): string {
  const messageDay = startOfLocalDay(new Date(iso));
  const today = startOfLocalDay(new Date());
  const label = longDate(messageDay);

  if (messageDay.getTime() === today.getTime()) {
    return `Today, ${label}`;
  }

  const yesterday = new Date(today);
  yesterday.setDate(yesterday.getDate() - 1);
  if (messageDay.getTime() === yesterday.getTime()) {
    return `Yesterday, ${label}`;
  }

  return label;
}