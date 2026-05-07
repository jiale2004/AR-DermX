import { Link, Navigate, useLocation } from "react-router-dom";

import { useAuth } from "../lib/auth.jsx";

export default function AdminRoute({ children }) {
  const { status, user } = useAuth();
  const location = useLocation();

  if (status === "loading") {
    return (
      <main
        role="status"
        aria-live="polite"
        className="min-h-screen flex items-center justify-center bg-primary text-secondary-700"
      >
        <p className="font-body text-base">Verifying session…</p>
      </main>
    );
  }

  if (status !== "authenticated") {
    return <Navigate to="/login" replace state={{ from: location }} />;
  }

  if (!user?.is_sysadmin) {
    return (
      <main className="min-h-screen bg-primary flex items-center justify-center px-4">
        <div className="card max-w-md p-8 text-center">
          <h1 className="font-heading text-2xl text-secondary-900">
            Sysadmin access required
          </h1>
          <p className="mt-3 font-body text-secondary-600">
            This console is limited to system administrators. Sign in with a
            sysadmin account on the main sign-in page, or open your personal
            account area.
          </p>
          <div className="mt-6 flex flex-col gap-3 sm:flex-row sm:justify-center">
            <Link
              to="/account"
              className="btn-accent inline-flex justify-center px-4 py-2 text-center"
            >
              My account
            </Link>
            <Link
              to="/login"
              className="inline-flex justify-center rounded-md border border-secondary-200 px-4 py-2 font-body text-secondary-800 transition hover:bg-primary-50"
            >
              Sign in
            </Link>
          </div>
        </div>
      </main>
    );
  }

  return children;
}
