import { useState } from "react";
import type { FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { ApiError } from "../api/client";

// The hosted demo seeds a shared, non-admin account (see app/seed.py) and
// builds with VITE_DEMO_LOGIN=true so visitors can skip registration.
const DEMO_LOGIN_ENABLED = import.meta.env.VITE_DEMO_LOGIN === "true";
const DEMO_USERNAME = "demo";
const DEMO_PASSWORD = "bibliotech-demo";

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function submitLogin(user: string, pass: string) {
    setError(null);
    setSubmitting(true);
    try {
      await login(user, pass);
      navigate("/");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Something went wrong");
    } finally {
      setSubmitting(false);
    }
  }

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    void submitLogin(username, password);
  }

  function handleDemoLogin() {
    setUsername(DEMO_USERNAME);
    setPassword(DEMO_PASSWORD);
    void submitLogin(DEMO_USERNAME, DEMO_PASSWORD);
  }

  return (
    <div className="auth-page">
      <form className="auth-card" onSubmit={handleSubmit}>
        <h1>Welcome back</h1>
        <p className="auth-subtitle">Log in to your BiblioTech account</p>

        <label>
          Username
          <input value={username} onChange={(e) => setUsername(e.target.value)} required autoFocus />
        </label>

        <label>
          Password
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
        </label>

        {error && <div className="form-error">{error}</div>}

        <button className="btn btn-primary btn-block" type="submit" disabled={submitting}>
          {submitting ? "Logging in..." : "Log in"}
        </button>

        {DEMO_LOGIN_ENABLED && (
          <div className="demo-login">
            <p>
              Just looking around? Use the shared demo account: <code>{DEMO_USERNAME}</code> /{" "}
              <code>{DEMO_PASSWORD}</code>
            </p>
            <button
              type="button"
              className="btn btn-ghost btn-block"
              onClick={handleDemoLogin}
              disabled={submitting}
            >
              Log in as the demo user
            </button>
          </div>
        )}

        <p className="auth-footer">
          Don't have an account? <Link to="/register">Sign up</Link>
        </p>
      </form>
    </div>
  );
}
