/**
 * Shared UI utilities for formatting and styling.
 */

/**
 * Format ISO datetime for display.
 * @param {string|null} iso
 * @returns {string}
 */
function formatDateTime(iso) {
  if (!iso) return "—";
  const date = new Date(iso);
  return date.toLocaleString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

/**
 * Format relative time.
 * @param {string|null} iso
 * @returns {string}
 */
function formatRelative(iso) {
  if (!iso) return "";
  const date = new Date(iso);
  const now = new Date();
  const diffMs = now - date;
  const diffMins = Math.floor(diffMs / 60000);

  if (diffMins < 1) return "just now";
  if (diffMins < 60) return `${diffMins}m ago`;
  const diffHours = Math.floor(diffMins / 60);
  if (diffHours < 24) return `${diffHours}h ago`;
  const diffDays = Math.floor(diffHours / 24);
  if (diffDays < 7) return `${diffDays}d ago`;
  return formatDateTime(iso);
}

/**
 * Get Tailwind classes for status badge.
 * @param {string} status
 * @returns {string}
 */
function statusBadgeClass(status) {
  const map = {
    open: "bg-blue-100 text-blue-800",
    in_progress: "bg-indigo-100 text-indigo-800",
    resolved: "bg-green-100 text-green-800",
    closed: "bg-gray-100 text-gray-700",
    cancelled: "bg-red-100 text-red-800",
  };
  return map[status] || "bg-gray-100 text-gray-700";
}

/**
 * Get Tailwind classes for priority badge.
 * @param {string} priority
 * @returns {string}
 */
function priorityBadgeClass(priority) {
  const map = {
    low: "bg-gray-100 text-gray-600",
    medium: "bg-yellow-100 text-yellow-800",
    high: "bg-orange-100 text-orange-800",
    critical: "bg-red-100 text-red-800",
  };
  return map[priority] || "bg-gray-100 text-gray-600";
}

/**
 * Get user initials for avatar placeholder.
 * @param {string} name
 * @returns {string}
 */
function getInitials(name) {
  if (!name) return "?";
  return name
    .split(" ")
    .map((part) => part[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();
}

/**
 * Get allowed next statuses for transition UI.
 * @param {string} currentStatus
 * @returns {string[]}
 */
function getAllowedTransitions(currentStatus) {
  return window.TicketAPI.VALID_TRANSITIONS[currentStatus] || [];
}

/**
 * Show a toast notification.
 * @param {string} message
 * @param {string} type - success | error | info
 */
function showToast(message, type = "info") {
  window.dispatchEvent(
    new CustomEvent("toast", { detail: { message, type } }),
  );
}

window.TicketUtils = {
  formatDateTime,
  formatRelative,
  statusBadgeClass,
  priorityBadgeClass,
  getInitials,
  getAllowedTransitions,
  showToast,
};
