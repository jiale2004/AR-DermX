import { useEffect, useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";

import AppFooter from "../components/AppFooter.jsx";
import MarketingShell from "../components/MarketingShell.jsx";
import { ConsentStore } from "../lib/consent.js";
import { useAuth } from "../lib/auth.jsx";

export default function RegisterPage() {
  const { registerAndSignIn, status } = useAuth();
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [acceptedTerms, setAcceptedTerms] = useState(false);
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

    if (!acceptedTerms) {
      setErrorMessage("Please accept the Terms of Service and Privacy Policy.");
      return;
    }

    setSubmitting(true);
    try {
      await registerAndSignIn(username, email, password);
      ConsentStore.accept();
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
          className="home-hero-panel w-full max-w-md"
        >
          <header className="mb-6 text-center">
            <h1
              id="register-heading"
              className="font-heading text-4xl font-bold text-figma-navy"
            >
              Create account
            </h1>
            <p className="mt-2 font-body text-sm text-figma-lavender">
              Use this account to review past scan results on the web.
            </p>
          </header>

          <form className="space-y-4" onSubmit={handleSubmit} noValidate>
            <div>
              <label
                htmlFor="reg-username"
                className="block font-body text-sm font-medium text-figma-navy"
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
                className="figma-input mt-1"
                placeholder="Username"
              />
            </div>

            <div>
              <label
                htmlFor="reg-email"
                className="block font-body text-sm font-medium text-figma-navy"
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
                className="figma-input mt-1"
                placeholder="you@example.com"
              />
            </div>

            <div>
              <label
                htmlFor="reg-password"
                className="block font-body text-sm font-medium text-figma-navy"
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
                className="figma-input mt-1"
                placeholder="At least 8 characters"
              />
            </div>

            <label className="flex items-start gap-3 font-body text-sm text-figma-navy">
              <input
                type="checkbox"
                className="mt-1"
                checked={acceptedTerms}
                onChange={(e) => setAcceptedTerms(e.target.checked)}
                required
              />
              <span>
                I agree to the{" "}
                <Link to="/terms" className="font-semibold text-accent hover:underline">
                  Terms of Service
                </Link>{" "}
                and{" "}
                <Link to="/privacy" className="font-semibold text-accent hover:underline">
                  Privacy Policy
                </Link>
                .
              </span>
            </label>

            {errorMessage ? (
              <p
                role="alert"
                className="rounded-lg bg-red-50 px-3 py-2 font-body text-sm text-red-800"
              >
                {errorMessage}
              </p>
            ) : null}

            <button
              type="submit"
              disabled={submitting || !acceptedTerms}
              className="btn-accent w-full min-h-12"
            >
              {submitting ? "Creating…" : "Create account"}
            </button>
          </form>

          <p className="mt-6 text-center">
            <Link to="/login" className="btn-figma-secondary inline-flex min-h-9 px-6">
              Sign in
            </Link>
          </p>
        </section>
      </main>
      <AppFooter compact />
    </MarketingShell>
  );
}
