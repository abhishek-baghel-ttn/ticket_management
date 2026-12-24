const ACCESS_KEY = "access_token";
const REFRESH_KEY = "refresh_token";
const EMAIL_KEY = "user_email";

export function storeTokens(
  email: string,
  tokens: { access: string; refresh: string },
): void {
  sessionStorage.setItem(ACCESS_KEY, tokens.access);
  sessionStorage.setItem(REFRESH_KEY, tokens.refresh);
  sessionStorage.setItem(EMAIL_KEY, email);
}

export function clearTokens(): void {
  sessionStorage.removeItem(ACCESS_KEY);
  sessionStorage.removeItem(REFRESH_KEY);
  sessionStorage.removeItem(EMAIL_KEY);
}

export function getAccessToken(): string | null {
  return sessionStorage.getItem(ACCESS_KEY);
}

export function getUserEmail(): string | null {
  return sessionStorage.getItem(EMAIL_KEY);
}

export function isAuthenticated(): boolean {
  return Boolean(getAccessToken());
}