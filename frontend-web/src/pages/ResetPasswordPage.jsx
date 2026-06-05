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
          className="w-full max-w-md card p-6 md:p-8"
        >
        <header className="mb-6 text-center">
          <p className="font-body text-sm tracking-widest uppercase text-secondary-500">
            <Link to="/" className="hover:text-accent-600">
              AR-DermX
            </Link>
          </p>
          <h1
            id="reset-heading"
            className="mt-2 font-heading text-3xl text-secondary-900"
          >
            New password
          </h1>
        </header>

        <form className="space-y-4" onSubmit={handleSubmit} noValidate>
          <div>
            <label
              htmlFor="reset-token"
              className="block font-body font-medium text-secondary-700"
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
              className="mt-1 w-full rounded-md border border-secondary-100 bg-primary-surface
                px-3 py-2 font-body text-sm text-secondary-900 placeholder:text-secondary-500
                focus:outline-none focus:ring-2 focus:ring-accent-500"
              placeholder="Paste token from email (or dev response)"
              autoComplete="off"
              spellCheck="false"
            />
          </div>

          <div>
            <label
              htmlFor="reset-password"
              className="block font-body font-medium text-secondary-700"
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
              className="mt-1 w-full rounded-md border border-secondary-100 bg-primary-surface
                px-3 py-2 font-body text-secondary-900 placeholder:text-secondary-500
                focus:outline-none focus:ring-2 focus:ring-accent-500"
            />
          </div>

          {errorMessage ? (
            <p
              role="alert"
              className="rounded-md bg-red-50 px-3 py-2 font-body text-sm text-red-800"
            >
              {errorMessage}
            </p>
          ) : null}

          {successMessage ? (
            <p className="rounded-md bg-primary-50 px-3 py-2 font-body text-sm text-secondary-800">
              {successMessage}{" "}
              <Link to="/login" className="text-accent-600 hover:underline">
                Sign in
              </Link>
            </p>
          ) : null}

          <button
            type="submit"
            disabled={submitting}
            className="btn-accent w-full"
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
