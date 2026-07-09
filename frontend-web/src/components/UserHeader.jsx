import { Link, useLocation } from "react-router-dom";

import { useAuth } from "../lib/auth.jsx";

const USER_NAV_ITEMS = [
  { to: "/scan", label: "New scan" },
  { to: "/account", label: "My results" },
  { to: "/disease-info", label: "Disease info" },
];

export default function UserHeader({ title }) {
  const { user, logout } = useAuth();
  const location = useLocation();

  return (
    <header className="site-header-light">
      <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-4 px-4 py-4 md:px-8">
        <div>
          <p className="font-body text-[11px] font-semibold text-figma-navy">
            <Link to="/" className="hover:text-accent">
              AR-DermX
            </Link>
          </p>
          <h1 className="font-heading text-xl font-bold text-figma-navy md:text-[22px]">
            {title}
          </h1>
        </div>

        <nav
          aria-label="User"
          className="flex flex-wrap items-center gap-2"
        >
          {USER_NAV_ITEMS.map((item) => {
            const isActive = location.pathname === item.to;
            return (
              <Link
                key={item.to}
                to={item.to}
                className={
                  isActive
                    ? "btn-accent min-h-9 px-3 py-2 text-xs"
                    : "btn-figma-secondary min-h-9 px-3 py-2 text-xs"
                }
              >
                {item.label}
              </Link>
            );
          })}
          {user?.is_sysadmin ? (
            <Link to="/admin" className="btn-figma-secondary min-h-9 px-3 py-2 text-xs">
              Admin console
            </Link>
          ) : null}
          <button
            type="button"
            onClick={logout}
            className="btn-figma-secondary min-h-9 px-3 py-2 text-xs"
          >
            Sign out
          </button>
        </nav>
      </div>
    </header>
  );
}
