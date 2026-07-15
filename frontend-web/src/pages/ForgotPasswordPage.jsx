import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import AppFooter from "../components/AppFooter.jsx";
import MarketingShell from "../components/MarketingShell.jsx";
import { api } from "../lib/api.js";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [message, setMessage] = useState("");
  const [debugToken, setDebugToken] = useState("");

  useEffect(() => {
    document.title = "AR-DermX — Forgot password";
  }, []);

  async function handleSubmit(event) {
    event.preventDefault();
    setMessage("");
    setDebugToken("");
    setSubmitting(true);
    try {
      const data = await api.forgotPassword(email.trim());
      setMessage(data.message || "Request processed.");
      if (data.debug_reset_token) {
        setDebugToken(data.debug_reset_token);
      }
    } catch (error) {
      setMessage(error.message || "Request failed.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <MarketingShell>
      <main className="flex flex-1 items-center justify-center px-4 py-12">
        <section
          aria-labelledby="forgot-heading"
          className="home-hero-panel w-full max-w-md"
        >
          <header className="mb-6 text-center">
            <h1
              id="forgot-heading"
              className="font-heading text-4xl font-bold text-figma-navy"
            >
              Forgot password
            </h1>
            <p className="mt-2 font-body text-sm text-figma-lavender">
              Enter your email and we will send reset instructions when delivery
              is enabled.
            </p>
          </header>

          <form className="space-y-4" onSubmit={handleSubmit} noValidate>
            <div>
              <label htmlFor="forgot-email" className="sr-only">
                Email
              </label>
              <input
                id="forgot-email"
                name="email"
                type="email"
                autoComplete="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="figma-input"
                placeholder="Email"
              />
            </div>

            <button
              type="submit"
              disabled={submitting}
              className="btn-accent w-full min-h-12"
            >
              {submitting ? "Sending…" : "Send reset link"}
            </button>
          </form>

          {message ? (
            <p className="mt-4 rounded-lg bg-white/80 px-3 py-2 font-body text-sm text-figma-navy">
              {message}
            </p>
          ) : null}

          {debugToken ? (
            <div className="mt-4 rounded-lg border border-figma-lavender bg-white/90 p-3">
              <p className="font-body text-xs font-medium text-figma-navy">
                Development reset token:
              </p>
              <p className="mt-2 break-all font-mono text-xs text-figma-navy">
                {debugToken}
              </p>
              <Link
                to={`/reset-password?token=${encodeURIComponent(debugToken)}`}
                className="mt-2 inline-block font-body text-sm text-accent hover:underline"
              >
                Open reset form with token
              </Link>
            </div>
          ) : null}

          <p className="mt-6 text-center">
            <Link to="/login" className="btn-figma-secondary inline-flex min-h-9 px-6">
              Back to sign in
            </Link>
          </p>
        </section>
      </main>
      <AppFooter compact />
    </MarketingShell>
  );
}
