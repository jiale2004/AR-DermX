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
          className="flex flex-1 items-center justify-center text-figma-lavender"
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
          <div className="figma-panel max-w-md p-8 text-center">
            <h1 className="font-heading text-2xl font-bold text-figma-navy">
              Sysadmin access required
            </h1>
            <p className="mt-3 font-body text-figma-lavender">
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
              <Link to="/login" className="btn-figma-secondary inline-flex justify-center px-4 py-2">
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
