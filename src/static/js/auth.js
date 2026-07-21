/**
 * Authentication helpers for JWT login flow.
 */

const SEED_ROLE_MAP = {
  "requestor@example.com": "requestor",
  "agent@example.com": "agent",
  "admin@example.com": "admin",
};

/**
 * Store auth tokens and user metadata after login.
 * @param {string} email
 * @param {object} tokens
 */
function storeAuth(email, tokens) {
  sessionStorage.setItem("access_token", tokens.access);
  sessionStorage.setItem("refresh_token", tokens.refresh);
  sessionStorage.setItem("user_email", email);

  const payload = window.TicketAPI.decodeJwtPayload(tokens.access);
  if (payload?.user_id) {
    sessionStorage.setItem("user_id", String(payload.user_id));
  }

  const role = SEED_ROLE_MAP[email.toLowerCase()] || "requestor";
  sessionStorage.setItem("user_role", role);
}

/**
 * Check if user is authenticated.
 * @returns {boolean}
 */
function isAuthenticated() {
  return Boolean(window.TicketAPI.getAccessToken());
}

/**
 * Require authentication or redirect to login.
 */
function requireAuth() {
  if (!isAuthenticated()) {
    window.TicketAPI.redirectToLogin();
  }
}

/**
 * Get current user metadata from session storage.
 * @returns {{ email: string, role: string, id: string|null }}
 */
function getCurrentUser() {
  return {
    email: sessionStorage.getItem("user_email") || "",
    role: sessionStorage.getItem("user_role") || "requestor",
    id: sessionStorage.getItem("user_id"),
  };
}

/**
 * Log out and redirect to login.
 */
function logout() {
  window.TicketAPI.redirectToLogin();
}

/**
 * Login with email and password.
 * @param {string} email
 * @param {string} password
 * @returns {Promise<{ ok: boolean, detail: string, fieldErrors: object }>}
 */
async function login(email, password) {
  const response = await fetch("/api/v1/auth/token/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });

  const data = await response.json();

  if (!response.ok) {
    const { fieldErrors, detail } = window.TicketAPI.parseApiErrors(data);
    return { ok: false, detail, fieldErrors };
  }

  storeAuth(email, data);
  return { ok: true, detail: "", fieldErrors: {} };
}

/**
 * Permission helpers mirroring backend rules (UI only).
 */
function canUpdateTicket(ticket, user) {
  if (user.role === "admin") return true;
  if (user.role === "requestor") return ticket.created_by?.id === Number(user.id);
  if (user.role === "agent") return ticket.assigned_to?.id === Number(user.id);
  return false;
}

function canAssignTicket(user) {
  return user.role === "admin";
}

function canCommentOnTicket(ticket, user) {
  return canUpdateTicket(ticket, user) || user.role === "admin";
}

window.TicketAuth = {
  login,
  logout,
  isAuthenticated,
  requireAuth,
  getCurrentUser,
  canUpdateTicket,
  canAssignTicket,
  canCommentOnTicket,
};
