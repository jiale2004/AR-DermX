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
          className="w-full max-w-md card p-6 md:p-8"
        >
        <header className="mb-6 text-center">
          <p className="font-body text-sm tracking-widest uppercase text-secondary-500">
            <Link to="/" className="hover:text-accent-600">
              AR-DermX
            </Link>
          </p>
          <h1
            id="forgot-heading"
            className="mt-2 font-heading text-3xl text-secondary-900"
          >
            Reset password
          </h1>
          <p className="mt-2 font-body text-sm text-secondary-500">
            We will send instructions to your email when delivery is enabled.
            For local development, the API can return a one-time token when{" "}
            <code className="rounded bg-primary-200 px-1 text-xs">
              EXPOSE_PASSWORD_RESET_TOKEN=true
            </code>{" "}
            is set on the server.
          </p>
        </header>

        <form className="space-y-4" onSubmit={handleSubmit} noValidate>
          <div>
            <label
              htmlFor="forgot-email"
              className="block font-body font-medium text-secondary-700"
            >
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
              className="mt-1 w-full rounded-md border border-secondary-100 bg-primary-surface
                px-3 py-2 font-body text-secondary-900 placeholder:text-secondary-500
                focus:outline-none focus:ring-2 focus:ring-accent-500"
            />
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="btn-accent w-full"
          >
            {submitting ? "Sending…" : "Continue"}
          </button>
        </form>

        {message ? (
          <p className="mt-4 rounded-md bg-primary-50 px-3 py-2 font-body text-sm text-secondary-800">
            {message}
          </p>
        ) : null}

        {debugToken ? (
          <div className="mt-4 rounded-md border border-accent-200 bg-primary-surface p-3">
            <p className="font-body text-xs font-medium text-secondary-700">
              Development reset token (paste on reset page):
            </p>
            <p className="mt-2 break-all font-mono text-xs text-secondary-900">
              {debugToken}
            </p>
            <Link
              to={`/reset-password?token=${encodeURIComponent(debugToken)}`}
              className="mt-2 inline-block font-body text-sm text-accent-600 hover:underline"
            >
              Open reset form with token
            </Link>
          </div>
        ) : null}

        <p className="mt-6 text-center font-body text-sm text-secondary-600">
          <Link to="/login" className="text-accent-600 hover:underline">
            Back to sign in
          </Link>
        </p>
        </section>
      </main>
      <AppFooter compact />
    </MarketingShell>
  );
}
