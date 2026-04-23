import { useEffect, useState } from "react";
import { Navigate, useLocation, useNavigate } from "react-router-dom";

import { useAuth } from "../lib/auth.jsx";

export default function Login() {
  const { login, status } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const redirectTo = location.state?.from?.pathname || "/dashboard";

  const [userId, setUserId] = useState("");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");

  useEffect(() => {
    document.title = "AR-DermX Admin — Sign in";
  }, []);

  if (status === "authenticated") {
    return <Navigate to={redirectTo} replace />;
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setErrorMessage("");
    setSubmitting(true);
    try {
      await login(userId.trim(), password);
      navigate(redirectTo, { replace: true });
    } catch (error) {
      setErrorMessage(error.message || "Unable to sign in.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="min-h-screen bg-primary flex items-center justify-center px-4 py-12">
      <section
        aria-labelledby="login-heading"
        className="w-full max-w-md card p-6 md:p-8"
      >
        <header className="mb-6 text-center">
          <p className="font-body text-sm tracking-widest uppercase text-secondary-500">
            AR-DermX
          </p>
          <h1
            id="login-heading"
            className="mt-2 font-heading text-3xl md:text-4xl text-secondary-900"
          >
            Admin Sign-in
          </h1>
          <p className="mt-2 font-body text-sm text-secondary-500">
            Authorized personnel only. Use your system administrator credentials.
          </p>
        </header>

        <form className="space-y-4" onSubmit={handleSubmit} noValidate>
          <div>
            <label
              htmlFor="userId"
              className="block font-body font-medium text-secondary-700"
            >
              User ID
            </label>
            <input
              id="userId"
              name="userId"
              type="text"
              inputMode="text"
              autoComplete="username"
              autoCapitalize="none"
              spellCheck="false"
              required
              value={userId}
              onChange={(event) => setUserId(event.target.value)}
              className="mt-1 w-full rounded-md border border-secondary-100 bg-primary-surface
                px-3 py-2 font-body text-secondary-900 placeholder:text-secondary-500
                focus:outline-none focus:ring-2 focus:ring-accent-500"
              placeholder="sysadmin"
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
              onChange={(event) => setPassword(event.target.value)}
              className="mt-1 w-full rounded-md border border-secondary-100 bg-primary-surface
                px-3 py-2 font-body text-secondary-900 placeholder:text-secondary-500
                focus:outline-none focus:ring-2 focus:ring-accent-500"
              placeholder="••••••••"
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

          <button
            type="submit"
            disabled={submitting}
            className="btn-accent w-full"
          >
            {submitting ? "Signing in…" : "Sign in"}
          </button>
        </form>
      </section>
    </main>
  );
}
