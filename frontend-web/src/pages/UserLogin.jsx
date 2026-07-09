import { useEffect, useState } from "react";
import { Link, Navigate, useLocation, useNavigate } from "react-router-dom";

import AppFooter from "../components/AppFooter.jsx";
import MarketingShell from "../components/MarketingShell.jsx";
import { useAuth } from "../lib/auth.jsx";

function postLoginPath(result, redirectTo) {
  if (result.is_sysadmin) {
    if (redirectTo.startsWith("/admin") && redirectTo !== "/login") {
      return redirectTo;
    }
    return "/admin";
  }
  if (redirectTo.startsWith("/admin")) {
    return "/account";
  }
  return redirectTo;
}

export default function UserLogin() {
  const { login, status, user } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const redirectTo = location.state?.from?.pathname || "/account";

  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");

  useEffect(() => {
    document.title = "AR-DermX — Sign in";
  }, []);

  if (status === "authenticated" && user?.is_sysadmin) {
    return <Navigate to="/admin" replace />;
  }
  if (status === "authenticated") {
    return <Navigate to={redirectTo} replace />;
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setErrorMessage("");
    setSubmitting(true);
    try {
      const result = await login({ identifier, password });
      navigate(postLoginPath(result, redirectTo), { replace: true });
    } catch (error) {
      setErrorMessage(error.message || "Unable to sign in.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <MarketingShell>
      <main className="flex flex-1 items-center justify-center px-4 py-12">
        <section
          aria-labelledby="login-heading"
          className="home-hero-panel w-full max-w-md"
        >
          <header className="mb-6 text-center">
            <p className="font-body text-sm font-semibold text-figma-navy">
              <Link to="/" className="hover:text-accent">
                AR-DermX
              </Link>
            </p>
            <h1
              id="login-heading"
              className="mt-2 font-heading text-4xl font-bold text-figma-navy"
            >
              Sign in
            </h1>
            <p className="mt-2 font-body text-sm text-figma-lavender">
              Email or username. Sysadmins use sysadmin.
            </p>
          </header>

          <form className="space-y-4" onSubmit={handleSubmit} noValidate>
            <div>
              <label htmlFor="identifier" className="sr-only">
                Email or username
              </label>
              <input
                id="identifier"
                name="identifier"
                type="text"
                autoComplete="username"
                autoCapitalize="none"
                spellCheck="false"
                required
                value={identifier}
                onChange={(e) => setIdentifier(e.target.value)}
                className="figma-input"
                placeholder="Email or username"
              />
            </div>

            <div>
              <label htmlFor="password" className="sr-only">
                Password
              </label>
              <input
                id="password"
                name="password"
                type="password"
                autoComplete="current-password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="figma-input"
                placeholder="Password"
              />
            </div>

            <div className="text-right">
              <Link
                to="/forgot-password"
                className="btn-figma-secondary inline-flex min-h-8 px-3 py-1.5 text-xs"
              >
                Forgot password?
              </Link>
            </div>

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
              disabled={submitting}
              className="btn-accent w-full min-h-12"
            >
              {submitting ? "Signing in…" : "Sign in"}
            </button>
          </form>

          <div className="mt-6 flex flex-col items-center gap-3">
            <Link to="/register" className="btn-figma-secondary min-h-9 px-6">
              Create one
            </Link>
            <Link to="/" className="btn-figma-secondary min-h-9 px-6">
              Back to home
            </Link>
          </div>
        </section>
      </main>
      <AppFooter compact />
    </MarketingShell>
  );
}
