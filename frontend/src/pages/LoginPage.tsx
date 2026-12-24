import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { login } from "../api/client";
import { storeTokens } from "../auth/token";

const DEV_SEED_EMAIL = "requestor@example.com";
const DEV_SEED_PASSWORD = "changeme123";

export function LoginPage() {
  const navigate = useNavigate();
  const [email, setEmail] = useState(
    import.meta.env.DEV ? DEV_SEED_EMAIL : "",
  );
  const [password, setPassword] = useState(
    import.meta.env.DEV ? DEV_SEED_PASSWORD : "",
  );
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const tokens = await login(email.trim(), password);
      storeTokens(email.trim(), tokens, tokens.name);
      navigate("/chat", { replace: true });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center chat-wallpaper px-4">
      <div className="w-full max-w-md rounded-2xl bg-white p-8 shadow-xl">
        <div className="mb-6 flex items-center gap-3">
          <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-chat-accent text-sm font-bold text-white">
            TM
          </span>
          <div>
            <h1 className="text-xl font-semibold text-chat-outgoing-text">
              Support Assistant
            </h1>
            <p className="text-sm text-chat-meta">Sign in to continue</p>
          </div>
        </div>

        <form className="space-y-4" onSubmit={handleSubmit}>
          <div>
            <label
              htmlFor="email"
              className="mb-1.5 block text-sm font-medium text-gray-700"
            >
              Email
            </label>
            <input
              id="email"
              type="email"
              autoComplete="username"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              className="w-full rounded-xl border border-gray-300 px-3 py-2.5 text-sm focus:border-chat-accent focus:outline-none focus:ring-2 focus:ring-chat-accent/30"
              required
            />
          </div>
          <div>
            <label
              htmlFor="password"
              className="mb-1.5 block text-sm font-medium text-gray-700"
            >
              Password
            </label>
            <input
              id="password"
              type="password"
              autoComplete="current-password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              className="w-full rounded-xl border border-gray-300 px-3 py-2.5 text-sm focus:border-chat-accent focus:outline-none focus:ring-2 focus:ring-chat-accent/30"
              required
            />
          </div>
          {error && (
            <p className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
              {error}
            </p>
          )}
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-xl bg-chat-accent py-3 text-sm font-semibold text-white shadow-md transition hover:bg-chat-accent-hover active:scale-[0.99] disabled:opacity-60"
          >
            {loading ? "Signing in…" : "Sign in"}
          </button>
        </form>

        {import.meta.env.DEV && (
          <p className="mt-6 text-center text-xs text-chat-meta">
            Dev: {DEV_SEED_EMAIL} / {DEV_SEED_PASSWORD}
          </p>
        )}
        <p className="mt-2 text-center text-sm">
          <Link
            to="/"
            className="text-chat-accent hover:underline"
            onClick={(event) => {
              event.preventDefault();
              window.location.href =
                import.meta.env.VITE_TICKETS_APP_URL ??
                "http://localhost:8002/dashboard/";
            }}
          >
            Back to tickets
          </Link>
        </p>
      </div>
    </div>
  );
}