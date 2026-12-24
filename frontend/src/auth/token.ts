const ACCESS_KEY = "access_token";
const REFRESH_KEY = "refresh_token";
const EMAIL_KEY = "user_email";
const NAME_KEY = "user_name";

const API_BASE = import.meta.env.VITE_API_URL?.replace(/\/$/, "") ?? "";

/** Seconds before expiry when we proactively refresh the access token. */
const REFRESH_BUFFER_SECONDS = 60;

export type JwtPayload = {
  exp?: number;
  user_id?: number;
};

let refreshInFlight: Promise<string | null> | null = null;

export function storeTokens(
  email: string,
  tokens: { access: string; refresh: string },
  name?: string,
): void {
  sessionStorage.setItem(ACCESS_KEY, tokens.access);
  sessionStorage.setItem(REFRESH_KEY, tokens.refresh);
  sessionStorage.setItem(EMAIL_KEY, email);
  if (name) {
    sessionStorage.setItem(NAME_KEY, name);
  } else {
    sessionStorage.removeItem(NAME_KEY);
  }
}

export function clearTokens(): void {
  sessionStorage.removeItem(ACCESS_KEY);
  sessionStorage.removeItem(REFRESH_KEY);
  sessionStorage.removeItem(EMAIL_KEY);
  sessionStorage.removeItem(NAME_KEY);
}

export function getUserName(): string | null {
  return sessionStorage.getItem(NAME_KEY);
}

export function setUserName(name: string): void {
  sessionStorage.setItem(NAME_KEY, name);
}

export function getAccessToken(): string | null {
  return sessionStorage.getItem(ACCESS_KEY);
}

export function getRefreshToken(): string | null {
  return sessionStorage.getItem(REFRESH_KEY);
}

export function setAccessToken(access: string): void {
  sessionStorage.setItem(ACCESS_KEY, access);
}

export function setRefreshToken(refresh: string): void {
  sessionStorage.setItem(REFRESH_KEY, refresh);
}

export function getUserEmail(): string | null {
  return sessionStorage.getItem(EMAIL_KEY);
}

/** Client-side JWT payload decode (metadata only; not verified). */
export function decodeJwtPayload(token: string): JwtPayload | null {
  try {
    const payload = token.split(".")[1];
    if (!payload) {
      return null;
    }
    const decoded = atob(payload.replace(/-/g, "+").replace(/_/g, "/"));
    return JSON.parse(decoded) as JwtPayload;
  } catch {
    return null;
  }
}

export function isAccessTokenExpiringSoon(
  bufferSeconds = REFRESH_BUFFER_SECONDS,
): boolean {
  const access = getAccessToken();
  if (!access) {
    return true;
  }
  const payload = decodeJwtPayload(access);
  if (!payload?.exp) {
    return false;
  }
  const now = Math.floor(Date.now() / 1000);
  return payload.exp <= now + bufferSeconds;
}

export function isAuthenticated(): boolean {
  return Boolean(getAccessToken() || getRefreshToken());
}

async function postRefresh(): Promise<string | null> {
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

  const data = (await response.json()) as {
    access: string;
    refresh?: string;
  };
  setAccessToken(data.access);
  if (data.refresh) {
    setRefreshToken(data.refresh);
  }
  return data.access;
}

/** Refresh access token; coalesces concurrent callers into one request. */
export function refreshAccessToken(): Promise<string | null> {
  if (!refreshInFlight) {
    refreshInFlight = postRefresh().finally(() => {
      refreshInFlight = null;
    });
  }
  return refreshInFlight;
}

/** Refresh when the access token is missing or close to expiry. */
export async function ensureValidAccessToken(): Promise<boolean> {
  if (!getRefreshToken()) {
    return Boolean(getAccessToken());
  }
  if (getAccessToken() && !isAccessTokenExpiringSoon()) {
    return true;
  }
  const access = await refreshAccessToken();
  return Boolean(access);
}