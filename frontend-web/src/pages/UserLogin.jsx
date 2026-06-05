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
          className="home-hero-panel w-full max-w-md p-6 md:p-8"
        >
          <header className="mb-6 text-center">
            <p className="font-body text-sm tracking-widest uppercase text-secondary-500">
              <Link to="/" className="hover:text-accent-600">
                AR-DermX
              </Link>
            </p>
            <h1
              id="login-heading"
              className="mt-2 font-heading text-3xl md:text-4xl text-secondary-900"
            >
              Sign in
            </h1>
            <p className="mt-2 font-body text-sm text-secondary-500">
              Use the email or username for your account. System administrators
              may use{" "}
              <span className="text-secondary-700">sysadmin</span>
              ).
            </p>
          </header>

          <form className="space-y-4" onSubmit={handleSubmit} noValidate>
            <div>
              <label
                htmlFor="identifier"
                className="block font-body font-medium text-secondary-700"
              >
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
                className="mt-1 w-full rounded-md border border-secondary-100 bg-primary-surface
                  px-3 py-2 font-body text-secondary-900 placeholder:text-secondary-500
                  focus:outline-none focus:ring-2 focus:ring-accent-500"
                placeholder="Email or username"
              />
            </div>

            <div>
              <label
                htmlFor="password"
                className="block font-body font-medium text-secondary-700"
              >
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
                className="mt-1 w-full rounded-md border border-secondary-100 bg-primary-surface
                  px-3 py-2 font-body text-secondary-900 placeholder:text-secondary-500
                  focus:outline-none focus:ring-2 focus:ring-accent-500"
                placeholder="••••••••"
              />
            </div>

            <div className="text-right">
              <Link
                to="/forgot-password"
                className="font-body text-sm text-accent-600 hover:underline"
              >
                Forgot password?
              </Link>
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
              {submitting ? "Signing in…" : "Sign in"}
            </button>
          </form>

          <p className="mt-6 text-center font-body text-sm text-secondary-600">
            No account?{" "}
            <Link
              to="/register"
              className="text-accent-600 font-medium hover:underline"
            >
              Create one
            </Link>
          </p>

          <p className="mt-4 text-center font-body text-sm text-secondary-500">
            <Link to="/" className="hover:text-accent-600">
              Back to home
            </Link>
          </p>
        </section>
      </main>
      <AppFooter compact />
    </MarketingShell>
  );
}
