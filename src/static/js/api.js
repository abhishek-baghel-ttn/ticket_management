/**
 * API client for DRF endpoints with JWT authentication.
 */

const API_BASE = "/api/v1";

const VALID_TRANSITIONS = {
  open: ["in_progress", "cancelled"],
  in_progress: ["resolved", "cancelled"],
  resolved: ["closed"],
  closed: [],
  cancelled: [],
};

const STATUS_LABELS = {
  open: "Open",
  in_progress: "In Progress",
  resolved: "Resolved",
  closed: "Closed",
  cancelled: "Cancelled",
};

const PRIORITY_LABELS = {
  low: "Low",
  medium: "Medium",
  high: "High",
  critical: "Critical",
};

/**
 * Parse API error response into a flat message map.
 * @param {object} data
 * @returns {{ fieldErrors: Record<string, string>, detail: string }}
 */
function parseApiErrors(data) {
  const fieldErrors = {};
  let detail = "";

  if (!data) {
    return { fieldErrors, detail: "An unexpected error occurred." };
  }

  if (data.errors && typeof data.errors === "object") {
    for (const [key, messages] of Object.entries(data.errors)) {
      const message = Array.isArray(messages) ? messages[0] : String(messages);
      if (key === "detail" || key === "non_field_errors") {
        detail = message;
      } else {
        fieldErrors[key] = message;
      }
    }
  } else if (data.detail) {
    detail = Array.isArray(data.detail) ? data.detail[0] : String(data.detail);
  }

  return { fieldErrors, detail: detail || "Request failed." };
}

/**
 * Get stored access token.
 * @returns {string|null}
 */
function getAccessToken() {
  return sessionStorage.getItem("access_token");
}

/**
 * Get stored refresh token.
 * @returns {string|null}
 */
function getRefreshToken() {
  return sessionStorage.getItem("refresh_token");
}

/**
 * Decode JWT payload without verification (client-side metadata only).
 * @param {string} token
 * @returns {object|null}
 */
function decodeJwtPayload(token) {
  try {
    const payload = token.split(".")[1];
    const decoded = atob(payload.replace(/-/g, "+").replace(/_/g, "/"));
    return JSON.parse(decoded);
  } catch {
    return null;
  }
}

/**
 * Refresh access token using refresh token.
 * @returns {Promise<string|null>}
 */
async function refreshAccessToken() {
  const refresh = getRefreshToken();
  if (!refresh) {
    return null;
  }

  const response = await fetch(`${API_BASE}/auth/token/refresh/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh }),
  });

  if (!response.ok) {
    return null;
  }

  const data = await response.json();
  sessionStorage.setItem("access_token", data.access);
  return data.access;
}

/**
 * Redirect to login and clear auth state.
 */
function redirectToLogin() {
  sessionStorage.removeItem("access_token");
  sessionStorage.removeItem("refresh_token");
  sessionStorage.removeItem("user_email");
  sessionStorage.removeItem("user_role");
  sessionStorage.removeItem("user_id");
  window.location.href = "/login/";
}

/**
 * Make an authenticated API request.
 * @param {string} path
 * @param {RequestInit} options
 * @param {boolean} retry
 * @returns {Promise<{ ok: boolean, status: number, data: any, fieldErrors: object, detail: string }>}
 */
async function apiRequest(path, options = {}, retry = true) {
  const token = getAccessToken();
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (response.status === 401 && retry && getRefreshToken()) {
    const newToken = await refreshAccessToken();
    if (newToken) {
      return apiRequest(path, options, false);
    }
    redirectToLogin();
    return { ok: false, status: 401, data: null, fieldErrors: {}, detail: "Session expired." };
  }

  if (response.status === 401) {
    redirectToLogin();
    return { ok: false, status: 401, data: null, fieldErrors: {}, detail: "Session expired." };
  }

  let data = null;
  const contentType = response.headers.get("content-type") || "";

  if (contentType.includes("application/json")) {
    data = await response.json();
  } else if (response.status !== 204) {
    data = await response.text();
  }

  const { fieldErrors, detail } = parseApiErrors(data);

  return {
    ok: response.ok,
    status: response.status,
    data,
    fieldErrors,
    detail,
  };
}

/**
 * Download CSV export with auth header.
 */
async function downloadCsvExport() {
  const token = getAccessToken();
  const response = await fetch(`${API_BASE}/tickets/export/`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });

  if (response.status === 401) {
    redirectToLogin();
    return;
  }

  if (!response.ok) {
    throw new Error("Export failed.");
  }

  const blob = await response.blob();
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "tickets.csv";
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
}

window.TicketAPI = {
  API_BASE,
  VALID_TRANSITIONS,
  STATUS_LABELS,
  PRIORITY_LABELS,
  getAccessToken,
  getRefreshToken,
  decodeJwtPayload,
  apiRequest,
  downloadCsvExport,
  redirectToLogin,
  parseApiErrors,
};
