import { Navigate, useLocation } from "react-router-dom";

import AppShell from "./AppShell.jsx";
import { useAuth } from "../lib/auth.jsx";

export default function ProtectedRoute({ children, loginPath = "/login" }) {
  const { status } = useAuth();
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
    return <Navigate to={loginPath} replace state={{ from: location }} />;
  }

  return children;
}
