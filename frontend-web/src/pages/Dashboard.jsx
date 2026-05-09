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

import { api } from "../lib/api.js";
import { useAuth } from "../lib/auth.jsx";

const NAV_ITEMS = [
  { id: "overview", label: "Overview" },
  { id: "model-report", label: "Model report" },
  { id: "scans", label: "Scan Records" },
  { id: "users", label: "Users" },
  { id: "diseases", label: "Disease Info" },
];

/** Static asset under Vite ``public/docs/`` — filename must match the file on disk. */
const MODEL_EVALUATION_FILENAME = "Evaluation_Report_b0(2).pdf";
const MODEL_EVALUATION_PDF_PATH = `/docs/${encodeURIComponent(MODEL_EVALUATION_FILENAME)}`;

function ModelEvaluationReportSection() {
  return (
    <section
      aria-labelledby="model-report-heading"
      className="mt-6 card overflow-hidden"
    >
      <div
        className="flex flex-col gap-3 border-b border-secondary-100 bg-primary-50 px-4 py-4
          sm:flex-row sm:items-center sm:justify-between md:px-6"
      >
        <div>
          <h3
            id="model-report-heading"
            className="text-lg md:text-xl text-secondary-900"
          >
            EfficientNet-B0 evaluation report
          </h3>
          <p className="mt-1 font-body text-sm text-secondary-500">
            Generated from the latest training run (metrics, confusion matrix, and
            class-wise performance).
          </p>
        </div>
        <a
          href={MODEL_EVALUATION_PDF_PATH}
          download={MODEL_EVALUATION_FILENAME}
          className="inline-flex shrink-0 items-center justify-center rounded-md border
            border-accent bg-accent px-4 py-2 font-body text-sm font-medium text-secondary-900
            transition hover:opacity-90 focus:outline-none focus:ring-2 focus:ring-accent-500"
        >
          Download PDF
        </a>
      </div>
      <iframe
        title="EfficientNet-B0 evaluation report PDF"
        src={`${MODEL_EVALUATION_PDF_PATH}#view=FitH`}
        className="h-[min(75vh,900px)] w-full border-0 bg-secondary-50"
      />
    </section>
  );
}

function StatCard({ label, value, hint }) {
  return (
    <article className="card p-4">
      <p className="font-body text-sm text-secondary-500">{label}</p>
      <p className="mt-2 font-heading text-2xl md:text-3xl text-secondary-900">
        {value}
      </p>
      {hint ? (
        <p className="mt-1 font-body text-xs text-secondary-500">{hint}</p>
      ) : null}
    </article>
  );
}

export default function Dashboard() {
  const { user, logout, token } = useAuth();
  const [activeSection, setActiveSection] = useState("overview");
  const [stats, setStats] = useState(null);
  const [statsStatus, setStatsStatus] = useState("loading");
  const [statsError, setStatsError] = useState("");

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

  const overview = stats?.overview;
  const chartData = (stats?.scans_per_disease || []).map((entry) => ({
    disease: entry.disease_name || entry.disease_code,
    scans: entry.scan_count,
  }));

  return (
    <div className="min-h-screen bg-primary text-primary-ink">
      <header className="bg-secondary-900 text-secondary-ink">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 md:px-8">
          <div>
            <p className="font-body text-xs tracking-widest uppercase text-secondary-100/70">
              AR-DermX
            </p>
            <h1 className="font-heading text-xl md:text-2xl">Admin Console</h1>
          </div>
          <div className="flex items-center gap-3 md:gap-4">
            <Link
              to="/"
              className="hidden font-body text-sm text-secondary-100/80 underline-offset-2 hover:underline sm:inline"
            >
              Site home
            </Link>
            <span
              className="hidden md:inline font-body text-sm text-secondary-100/80"
              aria-label="Signed in user"
            >
              {user?.id ? `${user.id}` : "—"}
              {user?.email ? ` · ${user.email}` : ""}
            </span>
            <button
              type="button"
              onClick={logout}
              className="rounded-md border border-secondary-100/30 px-3 py-1.5 font-body
                text-sm text-secondary-ink transition hover:bg-secondary-700
                focus:outline-none focus:ring-2 focus:ring-accent-500"
            >
              Sign out
            </button>
          </div>
        </div>
      </header>

      <div className="mx-auto flex max-w-7xl flex-col md:flex-row">
        <nav
          aria-label="Primary"
          className="bg-secondary-50 md:w-60 md:min-h-[calc(100vh-4rem)] border-b md:border-b-0 md:border-r border-secondary-100"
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
          className="flex-1 px-4 py-6 md:px-8 md:py-10"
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
                : activeSection === "model-report"
                  ? "Embedded copy of the current EfficientNet-B0 training evaluation artifact."
                  : "These sections will list scan records, user accounts, and disease metadata."}
            </p>
          </section>

          {activeSection === "model-report" ? (
            <ModelEvaluationReportSection />
          ) : null}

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
                    <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                    <XAxis
                      dataKey="disease"
                      tick={{ fontSize: 12, fill: "#4B5563" }}
                      interval={0}
                      angle={-20}
                      textAnchor="end"
                      height={60}
                    />
                    <YAxis
                      allowDecimals={false}
                      tick={{ fontSize: 12, fill: "#4B5563" }}
                    />
                    <Tooltip
                      contentStyle={{
                        borderRadius: 6,
                        border: "1px solid #E5E7EB",
                        fontFamily:
                          '"Source Sans Pro", system-ui, sans-serif',
                      }}
                    />
                    <Bar dataKey="scans" fill="#B08545" radius={[4, 4, 0, 0]} />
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
        </main>
      </div>
    </div>
  );
}
