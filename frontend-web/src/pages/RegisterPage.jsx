import { useEffect, useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";

import AppFooter from "../components/AppFooter.jsx";
import MarketingShell from "../components/MarketingShell.jsx";
import { useAuth } from "../lib/auth.jsx";

export default function RegisterPage() {
  const { registerAndSignIn, status } = useAuth();
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");

  useEffect(() => {
    document.title = "AR-DermX — Create account";
  }, []);

  if (status === "authenticated") {
    return <Navigate to="/account" replace />;
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setErrorMessage("");
    setSubmitting(true);
    try {
      await registerAndSignIn(username, email, password);
      navigate("/account", { replace: true });
    } catch (error) {
      setErrorMessage(error.message || "Unable to create account.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <MarketingShell>
      <main className="flex flex-1 items-center justify-center px-4 py-12">
        <section
          aria-labelledby="register-heading"
          className="home-hero-panel w-full max-w-md p-6 md:p-8"
        >
          <header className="mb-6 text-center">
            <p className="font-body text-sm tracking-widest uppercase text-secondary-500">
              <Link to="/" className="hover:text-accent-600">
                AR-DermX
              </Link>
            </p>
            <h1
              id="register-heading"
              className="mt-2 font-heading text-3xl md:text-4xl text-secondary-900"
            >
              Create account
            </h1>
            <p className="mt-2 font-body text-sm text-secondary-500">
              Use this account to review past scan results on the web.
            </p>
          </header>

          <form className="space-y-4" onSubmit={handleSubmit} noValidate>
            <div>
              <label
                htmlFor="reg-username"
                className="block font-body font-medium text-secondary-700"
              >
                Username
              </label>
              <input
                id="reg-username"
                name="username"
                type="text"
                autoComplete="username"
                autoCapitalize="none"
                spellCheck="false"
                required
                minLength={3}
                maxLength={64}
                pattern="[A-Za-z0-9_-]+"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="mt-1 w-full rounded-md border border-secondary-100 bg-primary-surface
                  px-3 py-2 font-body text-secondary-900 placeholder:text-secondary-500
                  focus:outline-none focus:ring-2 focus:ring-accent-500"
                placeholder="Username"
              />
              <p className="mt-1 font-body text-xs text-secondary-500">
                Use 3-64 letters, numbers, underscores, or hyphens.
              </p>
            </div>

            <div>
              <label
                htmlFor="reg-email"
                className="block font-body font-medium text-secondary-700"
              >
                Email
              </label>
              <input
                id="reg-email"
                name="email"
                type="email"
                autoComplete="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="mt-1 w-full rounded-md border border-secondary-100 bg-primary-surface
                  px-3 py-2 font-body text-secondary-900 placeholder:text-secondary-500
                  focus:outline-none focus:ring-2 focus:ring-accent-500"
                placeholder="you@example.com"
              />
            </div>

            <div>
              <label
                htmlFor="reg-password"
                className="block font-body font-medium text-secondary-700"
              >
                Password
              </label>
              <input
                id="reg-password"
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
                placeholder="At least 8 characters"
              />
              <p className="mt-1 font-body text-xs text-secondary-500">
                Minimum 8 characters.
              </p>
            </div>

            {errorMessage ? (
              <p
                role="alert"
                className="rounded-md bg-red-50 px-3 py-2 font-body text-sm text-red-800"
              >
                {errorMessage}
              </p>
            ) : null}

            <button
              type="submit"
              disabled={submitting}
              className="btn-accent w-full"
            >
              {submitting ? "Creating…" : "Create account"}
            </button>
          </form>

          <p className="mt-6 text-center font-body text-sm text-secondary-600">
            Already have an account?{" "}
            <Link
              to="/login"
              className="text-accent-600 font-medium hover:underline"
            >
              Sign in
            </Link>
          </p>
        </section>
      </main>
      <AppFooter compact />
    </MarketingShell>
  );
}
