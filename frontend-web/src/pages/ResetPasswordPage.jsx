import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";

import AppFooter from "../components/AppFooter.jsx";
import MarketingShell from "../components/MarketingShell.jsx";
import { api } from "../lib/api.js";

export default function ResetPasswordPage() {
  const [searchParams] = useSearchParams();
  const tokenFromQuery = searchParams.get("token") || "";

  const [token, setToken] = useState(tokenFromQuery);
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const [successMessage, setSuccessMessage] = useState("");

  useEffect(() => {
    document.title = "AR-DermX — Set new password";
  }, []);

  useEffect(() => {
    if (tokenFromQuery) setToken(tokenFromQuery);
  }, [tokenFromQuery]);

  async function handleSubmit(event) {
    event.preventDefault();
    setErrorMessage("");
    setSuccessMessage("");
    setSubmitting(true);
    try {
      const data = await api.resetPassword(token.trim(), password);
      setSuccessMessage(data.message || "Password updated.");
      setPassword("");
    } catch (error) {
      setErrorMessage(error.message || "Unable to reset password.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <MarketingShell>
      <main className="flex flex-1 items-center justify-center px-4 py-12">
        <section
          aria-labelledby="reset-heading"
          className="home-hero-panel w-full max-w-md"
        >
          <header className="mb-6 text-center">
            <h1
              id="reset-heading"
              className="font-heading text-4xl font-bold text-figma-navy"
            >
              New password
            </h1>
          </header>

          <form className="space-y-4" onSubmit={handleSubmit} noValidate>
            <div>
              <label
                htmlFor="reset-token"
                className="block font-body text-sm font-medium text-figma-navy"
              >
                Reset token
              </label>
              <input
                id="reset-token"
                name="token"
                type="text"
                required
                value={token}
                onChange={(e) => setToken(e.target.value)}
                className="figma-input mt-1"
                placeholder="Paste token from email"
                autoComplete="off"
                spellCheck="false"
              />
            </div>

            <div>
              <label
                htmlFor="reset-password"
                className="block font-body text-sm font-medium text-figma-navy"
              >
                New password
              </label>
              <input
                id="reset-password"
                name="password"
                type="password"
                autoComplete="new-password"
                required
                minLength={8}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="figma-input mt-1"
              />
            </div>

            {errorMessage ? (
              <p
                role="alert"
                className="rounded-lg bg-red-50 px-3 py-2 font-body text-sm text-red-800"
              >
                {errorMessage}
              </p>
            ) : null}

            {successMessage ? (
              <p className="rounded-lg bg-white/80 px-3 py-2 font-body text-sm text-figma-navy">
                {successMessage}{" "}
                <Link to="/login" className="text-accent hover:underline">
                  Sign in
                </Link>
              </p>
            ) : null}

            <button
              type="submit"
              disabled={submitting}
              className="btn-accent w-full min-h-12"
            >
              {submitting ? "Updating…" : "Update password"}
            </button>
          </form>
        </section>
      </main>
      <AppFooter compact />
    </MarketingShell>
  );
}
