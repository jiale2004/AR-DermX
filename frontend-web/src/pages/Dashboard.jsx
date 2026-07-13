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
import { api } from "../lib/api.js";
import { useAuth } from "../lib/auth.jsx";

const NAV_ITEMS = [
  { id: "overview", label: "Overview" },
  { id: "users", label: "Users" },
  { id: "diseases", label: "Disease Info" },
];

const ADMIN_DISPLAY_TIME_ZONE = "Asia/Hong_Kong";

const SCREENING_DISCLAIMER =
  "Screening aid only — not a diagnosis. Consult a clinician for medical decisions.";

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
      <p className="font-body text-[13px] text-figma-lavender">{label}</p>
      <p className="mt-2 font-heading text-3xl font-bold text-figma-navy">
        {value}
      </p>
      {hint ? (
        <p className="mt-1 font-body text-xs text-figma-lavender">{hint}</p>
      ) : null}
    </>
  );
  if (onClick) {
    return (
      <button
        type="button"
        onClick={onClick}
        className="figma-stat-card text-left transition hover:brightness-[1.02] focus:outline-none focus:ring-2 focus:ring-figma-cyan"
      >
        {content}
      </button>
    );
  }
  return (
    <article className="figma-stat-card">
      {content}
    </article>
  );
}

function AdminUsersSection({ users, status, errorMessage }) {
  return (
    <section aria-labelledby="users-heading" className="figma-panel mt-6 w-full p-4 md:p-6">
      <h3 id="users-heading" className="text-lg font-bold text-figma-navy md:text-xl">
        User details
      </h3>
      <p className="mt-1 font-body text-sm text-figma-lavender">
        Sysadmin-only directory. Per-user scan history (diagnoses, confidence,
        images) is not exposed for privacy — only scan counts are shown.
      </p>

      {status === "loading" ? (
        <p className="mt-6 font-body text-sm text-figma-lavender">Loading users…</p>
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
            <p className="font-body text-sm text-figma-lavender">No users found.</p>
          ) : (
            users.map((user) => {
              const scanCount =
                typeof user.scan_count === "number" ? user.scan_count : 0;
              return (
                <article
                  key={user.username}
                  className="figma-panel w-full p-4 md:p-5"
                >
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div className="grid flex-1 gap-3 sm:grid-cols-2 lg:grid-cols-5">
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
                      <div>
                        <p className="font-body text-xs uppercase tracking-wide text-secondary-500">
                          Scans
                        </p>
                        <p className="font-body text-sm font-semibold text-figma-navy">
                          {scanCount}
                        </p>
                      </div>
                    </div>
                    {user.is_sysadmin ? (
                      <span className="rounded-md bg-figma-navy/10 px-2 py-1 font-body text-xs font-semibold text-figma-navy">
                        Sysadmin
                      </span>
                    ) : null}
                  </div>
                </article>
              );
            })
          )}
        </div>
      ) : null}
    </section>
  );
}

function AdminDiseasesSection({
  diseases,
  status,
  errorMessage,
  onSave,
  savingCode,
}) {
  const [drafts, setDrafts] = useState({});

  useEffect(() => {
    const next = {};
    for (const row of diseases) {
      next[row.disease_code] = {
        disease_name: row.disease_name,
        description: row.description,
        clinical_advice: row.clinical_advice,
      };
    }
    setDrafts(next);
  }, [diseases]);

  function updateDraft(code, field, value) {
    setDrafts((prev) => ({
      ...prev,
      [code]: { ...prev[code], [field]: value },
    }));
  }

  return (
    <section
      aria-labelledby="diseases-heading"
      className="figma-panel mt-6 w-full p-4 md:p-6"
    >
      <h3
        id="diseases-heading"
        className="text-lg font-bold text-figma-navy md:text-xl"
      >
        Disease info (database)
      </h3>
      <p className="mt-1 font-body text-sm text-figma-lavender">
        Run 004 triage categories from disease_info. Edits update clinical advice
        returned on scan results. {SCREENING_DISCLAIMER}
      </p>

      {status === "loading" ? (
        <p className="mt-6 font-body text-sm text-figma-lavender">
          Loading diseases…
        </p>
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
          {diseases.length === 0 ? (
            <p className="font-body text-sm text-figma-lavender">
              No disease rows found. Restart the API so startup seed can run.
            </p>
          ) : (
            diseases.map((row) => {
              const draft = drafts[row.disease_code] || {
                disease_name: row.disease_name,
                description: row.description,
                clinical_advice: row.clinical_advice,
              };
              const isSaving = savingCode === row.disease_code;
              return (
                <article
                  key={row.disease_code}
                  className="figma-panel w-full space-y-3 p-4 md:p-5"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <p className="font-mono text-xs text-figma-lavender">
                      {row.disease_code}
                    </p>
                    <p className="font-body text-xs text-figma-lavender">
                      {row.scan_count} scan{row.scan_count === 1 ? "" : "s"}
                    </p>
                  </div>
                  <label className="block">
                    <span className="font-body text-xs uppercase tracking-wide text-secondary-500">
                      Display name
                    </span>
                    <input
                      className="figma-input mt-1 w-full"
                      value={draft.disease_name}
                      onChange={(event) =>
                        updateDraft(
                          row.disease_code,
                          "disease_name",
                          event.target.value,
                        )
                      }
                    />
                  </label>
                  <label className="block">
                    <span className="font-body text-xs uppercase tracking-wide text-secondary-500">
                      Description
                    </span>
                    <textarea
                      className="figma-input mt-1 min-h-[72px] w-full"
                      value={draft.description}
                      onChange={(event) =>
                        updateDraft(
                          row.disease_code,
                          "description",
                          event.target.value,
                        )
                      }
                    />
                  </label>
                  <label className="block">
                    <span className="font-body text-xs uppercase tracking-wide text-secondary-500">
                      Clinical advice
                    </span>
                    <textarea
                      className="figma-input mt-1 min-h-[72px] w-full"
                      value={draft.clinical_advice}
                      onChange={(event) =>
                        updateDraft(
                          row.disease_code,
                          "clinical_advice",
                          event.target.value,
                        )
                      }
                    />
                  </label>
                  <button
                    type="button"
                    className="btn-figma-primary min-h-9 px-4"
                    disabled={isSaving}
                    onClick={() => onSave(row.disease_code, draft)}
                  >
                    {isSaving ? "Saving…" : "Save"}
                  </button>
                </article>
              );
            })
          )}
        </div>
      ) : null}
    </section>
  );
}

export default function Dashboard() {
  const { logout, token } = useAuth();
  const [activeSection, setActiveSection] = useState("overview");
  const [stats, setStats] = useState(null);
  const [statsStatus, setStatsStatus] = useState("loading");
  const [statsError, setStatsError] = useState("");
  const [users, setUsers] = useState([]);
  const [usersStatus, setUsersStatus] = useState("idle");
  const [usersError, setUsersError] = useState("");
  const [diseases, setDiseases] = useState([]);
  const [diseasesStatus, setDiseasesStatus] = useState("idle");
  const [diseasesError, setDiseasesError] = useState("");
  const [savingDiseaseCode, setSavingDiseaseCode] = useState("");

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

  useEffect(() => {
    let cancelled = false;
    async function fetchDiseases() {
      if (!token || activeSection !== "diseases") return;
      setDiseasesStatus("loading");
      setDiseasesError("");
      try {
        const data = await api.getAdminDiseases(token);
        if (cancelled) return;
        setDiseases(data);
        setDiseasesStatus("ready");
      } catch (error) {
        if (cancelled) return;
        setDiseasesError(error.message || "Unable to load diseases.");
        setDiseasesStatus("error");
      }
    }
    fetchDiseases();
    return () => {
      cancelled = true;
    };
  }, [activeSection, token]);

  async function handleSaveDisease(diseaseCode, draft) {
    if (!token) return;
    setSavingDiseaseCode(diseaseCode);
    setDiseasesError("");
    try {
      const updated = await api.updateAdminDisease(token, diseaseCode, draft);
      setDiseases((prev) =>
        prev.map((row) =>
          row.disease_code === diseaseCode ? { ...row, ...updated } : row,
        ),
      );
      setDiseasesStatus("ready");
    } catch (error) {
      setDiseasesError(error.message || "Unable to save disease.");
      setDiseasesStatus("error");
    } finally {
      setSavingDiseaseCode("");
    }
  }

  const overview = stats?.overview;
  const chartData = (stats?.scans_per_disease || []).map((entry) => ({
    disease: entry.disease_name || entry.disease_code,
    scans: entry.scan_count,
  }));

  return (
    <AppShell className="min-h-screen">
      <header className="site-header-light">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 md:px-8">
          <div>
            <p className="font-body text-[11px] font-semibold text-figma-navy">
              AR-DermX
            </p>
            <h1 className="font-heading text-xl font-bold text-figma-navy md:text-[22px]">
              Admin Console
            </h1>
          </div>
          <div className="flex items-center gap-3">
            <Link to="/" className="btn-figma-secondary min-h-8 px-3 py-1.5 text-xs">
              Site home
            </Link>
            <button
              type="button"
              onClick={logout}
              className="btn-figma-secondary min-h-8 px-3 py-1.5 text-xs"
            >
              Sign out
            </button>
          </div>
        </div>
      </header>

      <div className="mx-auto flex w-full max-w-7xl flex-1 flex-col md:flex-row">
        <nav
          aria-label="Primary"
          className="figma-admin-sidebar md:w-60 md:min-h-[calc(100vh-4rem)]"
        >
          <ul className="flex md:block overflow-x-auto md:overflow-visible py-3 md:py-0">
            {NAV_ITEMS.map((item) => {
              const isActive = activeSection === item.id;
              return (
                <li key={item.id} className="flex-shrink-0">
                  <button
                    type="button"
                    onClick={() => setActiveSection(item.id)}
                    aria-current={isActive ? "page" : undefined}
                    className={isActive ? "figma-nav-item-active" : "figma-nav-item"}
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
          className="figma-page-content min-w-0 w-full flex-1 px-4 py-6 md:px-8 md:py-10"
          aria-labelledby="dashboard-heading"
        >
          <section aria-labelledby="dashboard-heading">
            <h2
              id="dashboard-heading"
              className="font-heading text-3xl font-bold text-figma-navy"
            >
              {NAV_ITEMS.find((item) => item.id === activeSection)?.label}
            </h2>
            <p className="mt-1 font-body text-figma-lavender">
              {activeSection === "overview"
                ? "System-wide counts refreshed from the backend on every sign-in."
                : activeSection === "diseases"
                  ? "Editable disease_info rows used for triage clinical advice."
                  : "Registered user accounts and scan counts (no per-scan details)."}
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
              onClick={() => setActiveSection("diseases")}
            />
            <StatCard
              label="Sysadmins"
              value={statsStatus === "ready" ? overview.total_sysadmins : "—"}
            />
          </section>

          <section
            aria-labelledby="chart-heading"
            className="figma-panel mt-6 p-4 md:p-6"
          >
            <h3
              id="chart-heading"
              className="text-lg font-semibold text-figma-navy md:text-xl"
            >
              Scans per disease
            </h3>
            <p className="mt-1 font-body text-sm text-figma-lavender">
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
                    <Bar dataKey="scans" fill="#4274D9" radius={[4, 4, 0, 0]} />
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
                  className="flex h-full items-center justify-center rounded-lg border border-dashed border-figma-lavender bg-white/40"
                >
                  <p className="font-body text-sm text-figma-lavender">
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

          {activeSection === "diseases" ? (
            <AdminDiseasesSection
              diseases={diseases}
              status={diseasesStatus}
              errorMessage={diseasesError}
              onSave={handleSaveDisease}
              savingCode={savingDiseaseCode}
            />
          ) : null}
        </main>
      </div>
      <AppFooter compact />
    </AppShell>
  );
}
