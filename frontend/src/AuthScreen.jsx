
import { useState } from "react";
import "./AuthScreen.css";
import { API_BASE_URL } from "./api";

async function readAuthResponse(response) {
  const result = await response.json().catch(() => ({}));

  if (!response.ok) {
    const detail = result.detail;

    if (Array.isArray(detail)) {
      throw new Error(
        detail.map((item) => item.msg || "Invalid input").join(" ")
      );
    }

    throw new Error(
      typeof detail === "string"
        ? detail
        : "The request could not be completed."
    );
  }

  return result;
}

export default function AuthScreen({ onAuthenticated }) {
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [workspaceName, setWorkspaceName] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event) {
    event.preventDefault();

    if (loading) return;

    setLoading(true);
    setError("");

    const isRegister = mode === "register";

    const payload = isRegister
      ? {
          email: email.trim(),
          password,
          workspace_name: workspaceName.trim(),
        }
      : {
          email: email.trim(),
          password,
        };

    try {
      const response = await fetch(
        `${API_BASE_URL}/api/v1/auth/${isRegister ? "register" : "login"}`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(payload),
        }
      );

      const result = await readAuthResponse(response);
      onAuthenticated(result);
    } catch (requestError) {
      setError(requestError.message || "Authentication failed.");
    } finally {
      setLoading(false);
    }
  }

  function switchMode(nextMode) {
    setMode(nextMode);
    setError("");
    setPassword("");
  }

  return (
    <main className="auth-page">
      <section className="auth-card">
        <div className="auth-brand">
          <div className="auth-brand-logo">S</div>

          <div>
            <h1>SupportFlow</h1>
            <span>AI SUPPORT PLATFORM</span>
          </div>
        </div>

        <div className="auth-heading">
          <div className="auth-eyebrow">WORKSPACE ACCESS</div>

          <h2>
            {mode === "login"
              ? "Welcome back"
              : "Create your workspace"}
          </h2>

          <p>
            {mode === "login"
              ? "Sign in to continue to your support workspace."
              : "Create an account to get started with SupportFlow."}
          </p>
        </div>

        <form className="auth-form" onSubmit={handleSubmit}>
          {mode === "register" && (
            <label>
              Workspace name

              <input
                type="text"
                value={workspaceName}
                onChange={(event) => setWorkspaceName(event.target.value)}
                placeholder="e.g. Acme Support"
                minLength={2}
                autoComplete="organization"
                required
              />
            </label>
          )}

          <label>
            Email address

            <input
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="you@example.com"
              autoComplete="email"
              required
            />
          </label>

          <label>
            Password

            <input
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              placeholder="Enter your password"
              autoComplete={
                mode === "login" ? "current-password" : "new-password"
              }
              minLength={8}
              required
            />
          </label>

          {error && (
            <p className="auth-error" role="alert">
              {error}
            </p>
          )}

          <button
            className="auth-submit"
            type="submit"
            disabled={loading}
          >
            {loading
              ? "Please wait..."
              : mode === "login"
                ? "Sign in"
                : "Create account"}
          </button>
        </form>

        <div className="auth-switch">
          {mode === "login" ? (
            <>
              Don't have an account?{" "}
              <button
                type="button"
                onClick={() => switchMode("register")}
              >
                Create account
              </button>
            </>
          ) : (
            <>
              Already have an account?{" "}
              <button
                type="button"
                onClick={() => switchMode("login")}
              >
                Sign in
              </button>
            </>
          )}
        </div>

        <p className="auth-footer">
          SupportFlow AI · Provider-independent customer support
        </p>
      </section>
    </main>
  );
}
