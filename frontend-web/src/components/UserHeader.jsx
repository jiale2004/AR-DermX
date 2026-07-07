import { Link, useLocation } from "react-router-dom";

import { useAuth } from "../lib/auth.jsx";

const USER_NAV_ITEMS = [
  { to: "/scan", label: "New scan" },
  { to: "/account", label: "My results" },
  { to: "/disease-info", label: "Disease info" },
];

function navClass(isActive) {
  return (
    "inline-flex min-h-11 items-center rounded-md border px-3 py-2 font-body text-sm " +
    "font-semibold transition focus:outline-none focus:ring-2 focus:ring-accent-500 " +
    (isActive
      ? "border-accent bg-primary-50 text-accent"
      : "border-secondary-100 text-secondary-800 hover:bg-primary-50")
  );
}

export default function UserHeader({ title }) {
  const { user, logout } = useAuth();
  const location = useLocation();

  return (
    <header className="border-b border-secondary-100 bg-primary-surface/95 backdrop-blur-sm">
      <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-4 px-4 py-4 md:px-8">
        <div>
          <p className="font-body text-xs font-semibold uppercase tracking-widest text-secondary-500">
            <Link to="/" className="hover:text-accent">
              AR-DermX
            </Link>
          </p>
          <h1 className="font-heading text-xl text-secondary-900 md:text-2xl">
            {title}
          </h1>
          <p className="mt-1 font-body text-sm text-secondary-600">
            {user?.email}
          </p>
        </div>

        <nav
          aria-label="User"
          className="flex flex-wrap items-center gap-2"
        >
          {USER_NAV_ITEMS.map((item) => (
            <Link
              key={item.to}
              to={item.to}
              className={navClass(location.pathname === item.to)}
            >
              {item.label}
            </Link>
          ))}
          {user?.is_sysadmin ? (
            <Link to="/admin" className={navClass(false)}>
              Admin console
            </Link>
          ) : null}
          <button
            type="button"
            onClick={logout}
            className={navClass(false)}
          >
            Sign out
          </button>
        </nav>
      </div>
    </header>
  );
}
