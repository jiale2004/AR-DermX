import { Link, Navigate, useLocation } from "react-router-dom";

import AppShell from "./AppShell.jsx";
import { useAuth } from "../lib/auth.jsx";

export default function AdminRoute({ children }) {
  const { status, user } = useAuth();
  const location = useLocation();

  if (status === "loading") {
    return (
      <AppShell>
        <main
          role="status"
          aria-live="polite"
          className="flex flex-1 items-center justify-center text-secondary-700"
        >
          <p className="font-body text-base">Verifying session…</p>
        </main>
      </AppShell>
    );
  }

  if (status !== "authenticated") {
    return <Navigate to="/login" replace state={{ from: location }} />;
  }

  if (!user?.is_sysadmin) {
    return (
      <AppShell>
        <main className="flex flex-1 items-center justify-center px-4 py-12">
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
                className="inline-flex min-h-11 items-center justify-center rounded-md border border-secondary-200 px-4 py-2 font-body font-semibold text-secondary-800 transition hover:bg-primary-50"
              >
                Sign in
              </Link>
            </div>
          </div>
        </main>
      </AppShell>
    );
  }

  return children;
}
