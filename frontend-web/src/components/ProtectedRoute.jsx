import { Navigate, useLocation } from "react-router-dom";

import { useAuth } from "../lib/auth.jsx";

export default function ProtectedRoute({ children, loginPath = "/login" }) {
  const { status } = useAuth();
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
    return <Navigate to={loginPath} replace state={{ from: location }} />;
  }

  return children;
}
