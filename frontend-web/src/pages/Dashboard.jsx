import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import AppFooter from "../components/AppFooter.jsx";
import AppShell from "../components/AppShell.jsx";
import DiseaseEncyclopedia from "../components/DiseaseEncyclopedia.jsx";
import { api } from "../lib/api.js";
import { useAuth } from "../lib/auth.jsx";

const NAV_ITEMS = [
  { id: "overview", label: "Overview" },
  { id: "users", label: "Users" },
  { id: "diseases", label: "Disease Info" },
];

const ADMIN_DISPLAY_TIME_ZONE = "Asia/Hong_Kong";

function formatDateTime(value) {
  if (!value) return "—";
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
    timeZone: ADMIN_DISPLAY_TIME_ZONE,
  }).format(new Date(value));
}

function StatCard({ label, value, hint, onClick }) {
  const content = (
    <>
      <p className="font-body text-sm text-secondary-500">{label}</p>
      <p className="mt-2 font-heading text-2xl md:text-3xl text-secondary-900">
        {value}
      </p>
      {hint ? (
        <p className="mt-1 font-body text-xs text-secondary-500">{hint}</p>
      ) : null}
    </>
  );
  if (onClick) {
    return (
      <button
        type="button"
        onClick={onClick}
        className="card p-4 text-left transition hover:border-accent hover:bg-primary-50 focus:outline-none focus:ring-2 focus:ring-accent-500"
      >
        {content}
      </button>
    );
  }
  return (
    <article className="card p-4">
      {content}
    </article>
  );
}

function AdminUsersSection({ users, status, errorMessage }) {
  return (
    <section aria-labelledby="users-heading" className="mt-6 w-full card p-4 md:p-6">
      <h3 id="users-heading" className="text-lg md:text-xl text-secondary-900">
        User details
      </h3>
      <p className="mt-1 font-body text-sm text-secondary-500">
        Sysadmin-only user directory with stored password hashes for audit and
        debugging.
      </p>

      {status === "loading" ? (
        <p className="mt-6 font-body text-sm text-secondary-500">Loading users…</p>
      ) : null}

      {status === "error" ? (
        <p
          role="alert"
          className="mt-4 rounded-md bg-red-50 px-3 py-2 font-body text-sm text-red-800"
        >
          {errorMessage}
        </p>
      ) : null}

      {status === "ready" ? (
        <div className="mt-6 space-y-4">
          {users.length === 0 ? (
            <p className="font-body text-sm text-secondary-500">No users found.</p>
          ) : (
            users.map((user) => (
              <article
                key={user.username}
                className="w-full rounded-lg border border-secondary-100 bg-primary-surface p-4 md:p-5"
              >
                <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
                  <div>
                    <p className="font-body text-xs uppercase tracking-wide text-secondary-500">
                      Username
                    </p>
                    <p className="font-body text-sm font-semibold text-secondary-900">
                      {user.username}
                    </p>
                  </div>
                  <div>
                    <p className="font-body text-xs uppercase tracking-wide text-secondary-500">
                      Email
                    </p>
                    <p className="font-body text-sm text-secondary-800">
                      {user.email}
                    </p>
                  </div>
                  <div>
                    <p className="font-body text-xs uppercase tracking-wide text-secondary-500">
                      Register date
                    </p>
                    <p className="font-body text-sm text-secondary-800">
                      {formatDateTime(user.register_date)}
                    </p>
                  </div>
                  <div>
                    <p className="font-body text-xs uppercase tracking-wide text-secondary-500">
                      Last login date
                    </p>
                    <p className="font-body text-sm text-secondary-800">
                      {formatDateTime(user.last_login_date)}
                    </p>
                  </div>
                </div>

                <div className="mt-4">
                  <p className="font-body text-xs uppercase tracking-wide text-secondary-500">
                    Encrypted password
                  </p>
                  <p className="mt-1 break-all rounded-md bg-secondary-50 px-3 py-2 font-mono text-xs text-secondary-800">
                    {user.encrypted_password}
                  </p>
                </div>
              </article>
            ))
          )}
        </div>
      ) : null}
    </section>
  );
}

export default function Dashboard() {
  const { user, logout, token } = useAuth();
  const [activeSection, setActiveSection] = useState("overview");
  const [stats, setStats] = useState(null);
  const [statsStatus, setStatsStatus] = useState("loading");
  const [statsError, setStatsError] = useState("");
  const [users, setUsers] = useState([]);
  const [usersStatus, setUsersStatus] = useState("idle");
  const [usersError, setUsersError] = useState("");

  useEffect(() => {
    let cancelled = false;
    async function fetchStats() {
      if (!token) return;
      setStatsStatus("loading");
      setStatsError("");
      try {
        const data = await api.getAdminStats(token);
        if (cancelled) return;
        setStats(data);
        setStatsStatus("ready");
      } catch (error) {
        if (cancelled) return;
        setStatsError(error.message || "Unable to load stats.");
        setStatsStatus("error");
      }
    }
    fetchStats();
    return () => {
      cancelled = true;
    };
  }, [token]);

  useEffect(() => {
    let cancelled = false;
    async function fetchUsers() {
      if (!token || activeSection !== "users") return;
      setUsersStatus("loading");
      setUsersError("");
      try {
        const data = await api.getAdminUsers(token);
        if (cancelled) return;
        setUsers(data);
        setUsersStatus("ready");
      } catch (error) {
        if (cancelled) return;
        setUsersError(error.message || "Unable to load users.");
        setUsersStatus("error");
      }
    }
    fetchUsers();
    return () => {
      cancelled = true;
    };
  }, [activeSection, token]);

  const overview = stats?.overview;
  const chartData = (stats?.scans_per_disease || []).map((entry) => ({
    disease: entry.disease_name || entry.disease_code,
    scans: entry.scan_count,
  }));

  return (
    <AppShell className="min-h-screen">
      <header className="sticky top-0 z-10 border-b border-secondary-100 bg-primary-surface/95 backdrop-blur-sm">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 md:px-8">
          <div>
            <p className="font-body text-xs font-semibold uppercase tracking-wide text-secondary-500">
              AR-DermX
            </p>
            <h1 className="font-heading text-xl text-secondary-900 md:text-2xl">
              Admin Console
            </h1>
          </div>
          <div className="flex items-center gap-3 md:gap-4">
            <Link
              to="/"
              className="hidden font-body text-sm text-accent underline-offset-2 hover:underline sm:inline"
            >
              Site home
            </Link>
            <span
              className="hidden font-body text-sm text-secondary-600 md:inline"
              aria-label="Signed in user"
            >
              {user?.id ? `${user.id}` : "—"}
              {user?.email ? ` · ${user.email}` : ""}
            </span>
            <button
              type="button"
              onClick={logout}
              className="inline-flex min-h-11 items-center rounded-md border border-secondary-100
                px-3 py-2 font-body text-sm font-semibold text-secondary-800 transition
                hover:bg-primary-50 focus:outline-none focus:ring-2 focus:ring-accent-500"
            >
              Sign out
            </button>
          </div>
        </div>
      </header>

      <div className="mx-auto flex w-full max-w-7xl flex-1 flex-col md:flex-row">
        <nav
          aria-label="Primary"
          className="shrink-0 bg-secondary-50 md:w-60 md:min-h-[calc(100vh-4rem)] border-b md:border-b-0 md:border-r border-secondary-100"
        >
          <ul className="flex md:block overflow-x-auto md:overflow-visible">
            {NAV_ITEMS.map((item) => {
              const isActive = activeSection === item.id;
              return (
                <li key={item.id} className="flex-shrink-0">
                  <button
                    type="button"
                    onClick={() => setActiveSection(item.id)}
                    aria-current={isActive ? "page" : undefined}
                    className={
                      "w-full whitespace-nowrap px-4 py-3 text-left font-body font-medium transition " +
                      "focus:outline-none focus:ring-2 focus:ring-accent-500 " +
                      (isActive
                        ? "bg-primary-surface text-secondary-900 border-l-4 md:border-l-4 border-accent"
                        : "text-secondary-700 hover:bg-primary-surface")
                    }
                  >
                    {item.label}
                  </button>
                </li>
              );
            })}
          </ul>
        </nav>

        <main
          id="main-content"
          className="min-w-0 w-full flex-1 px-4 py-6 md:px-8 md:py-10"
          aria-labelledby="dashboard-heading"
        >
          <section aria-labelledby="dashboard-heading">
            <h2
              id="dashboard-heading"
              className="font-heading text-2xl md:text-3xl text-secondary-900"
            >
              {NAV_ITEMS.find((item) => item.id === activeSection)?.label}
            </h2>
            <p className="mt-1 font-body text-secondary-500">
              {activeSection === "overview"
                ? "System-wide counts refreshed from the backend on every sign-in."
                : activeSection === "diseases"
                  ? "Clinical reference notes for the supported classifier categories."
                  : "Registered user accounts and credential metadata."}
            </p>
          </section>

          {activeSection === "overview" ? (
            <>
          <section
            aria-labelledby="metrics-heading"
            className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4"
          >
            <h3 id="metrics-heading" className="sr-only">
              Key metrics
            </h3>
            <StatCard
              label="Total users"
              value={statsStatus === "ready" ? overview.total_users : "—"}
              onClick={() => setActiveSection("users")}
              hint={
                statsStatus === "ready"
                  ? `${overview.total_sysadmins} sysadmin${overview.total_sysadmins === 1 ? "" : "s"}`
                  : undefined
              }
            />
            <StatCard
              label="Total scans"
              value={statsStatus === "ready" ? overview.total_scans : "—"}
            />
            <StatCard
              label="Diseases tracked"
              value={statsStatus === "ready" ? overview.total_diseases : "—"}
            />
            <StatCard
              label="Backend status"
              value={
                statsStatus === "loading"
                  ? "Loading…"
                  : statsStatus === "ready"
                    ? "Reachable"
                    : "Unreachable"
              }
              hint={statsStatus === "error" ? statsError : undefined}
            />
          </section>

          <section
            aria-labelledby="chart-heading"
            className="mt-6 card p-4 md:p-6"
          >
            <h3
              id="chart-heading"
              className="text-lg md:text-xl text-secondary-900"
            >
              Scans per disease
            </h3>
            <p className="mt-1 font-body text-sm text-secondary-500">
              Counts grouped by disease code. Zero-scan diseases are included so
              gaps in coverage stay visible.
            </p>
            <div className="mt-4 h-56 md:h-72">
              {statsStatus === "ready" && chartData.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={chartData}
                    margin={{ top: 8, right: 12, left: 0, bottom: 8 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#E1E5E8" />
                    <XAxis
                      dataKey="disease"
                      tick={{ fontSize: 12, fill: "#6B7280" }}
                      interval={0}
                      angle={-20}
                      textAnchor="end"
                      height={60}
                    />
                    <YAxis
                      allowDecimals={false}
                      tick={{ fontSize: 12, fill: "#6B7280" }}
                    />
                    <Tooltip
                      contentStyle={{
                        borderRadius: 6,
                        border: "1px solid #E1E5E8",
                        fontFamily:
                          '"Source Sans Pro", system-ui, sans-serif',
                      }}
                    />
                    <Bar dataKey="scans" fill="#0057B7" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <div
                  role="img"
                  aria-label={
                    statsStatus === "loading"
                      ? "Loading chart data"
                      : statsStatus === "error"
                        ? "Chart unavailable"
                        : "No disease records yet"
                  }
                  className="h-full rounded-md border border-dashed border-secondary-100 bg-primary-50 flex items-center justify-center"
                >
                  <p className="font-body text-sm text-secondary-500">
                    {statsStatus === "loading"
                      ? "Loading chart…"
                      : statsStatus === "error"
                        ? statsError
                        : "No disease records yet."}
                  </p>
                </div>
              )}
            </div>
          </section>
            </>
          ) : null}

          {activeSection === "users" ? (
            <AdminUsersSection
              users={users}
              status={usersStatus}
              errorMessage={usersError}
            />
          ) : null}

          {activeSection === "diseases" ? <DiseaseEncyclopedia /> : null}
        </main>
      </div>
      <AppFooter compact />
    </AppShell>
  );
}
