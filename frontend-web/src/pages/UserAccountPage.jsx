import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import AppFooter from "../components/AppFooter.jsx";
import AppShell from "../components/AppShell.jsx";
import UserHeader from "../components/UserHeader.jsx";
import { api } from "../lib/api.js";
import { useAuth } from "../lib/auth.jsx";

function formatConfidence(value) {
  if (typeof value !== "number" || Number.isNaN(value)) return "—";
  return `${(value * 100).toFixed(1)}%`;
}

export default function UserAccountPage() {
  const { token, user, updateProfile } = useAuth();
  const [scans, setScans] = useState([]);
  const [status, setStatus] = useState("loading");
  const [errorMessage, setErrorMessage] = useState("");

  const [displayName, setDisplayName] = useState("");
  const [age, setAge] = useState("");
  const [profileStatus, setProfileStatus] = useState("idle");
  const [profileMessage, setProfileMessage] = useState("");

  useEffect(() => {
    document.title = "AR-DermX — My results";
  }, []);

  useEffect(() => {
    if (!user) return;
    setDisplayName(user.display_name ?? "");
    setAge(user.age != null ? String(user.age) : "");
  }, [user]);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      if (!token) return;
      setStatus("loading");
      setErrorMessage("");
      try {
        const rows = await api.getMyScans(token);
        if (!cancelled) {
          setScans(rows);
          setStatus("ready");
        }
      } catch (e) {
        if (!cancelled) {
          setErrorMessage(e.message || "Unable to load results.");
          setStatus("error");
        }
      }
    }
    load();
    return () => {
      cancelled = true;
    };
  }, [token]);

  async function handleSaveProfile(event) {
    event.preventDefault();
    setProfileMessage("");
    setProfileStatus("saving");

    const trimmedName = displayName.trim();
    const ageTrimmed = age.trim();
    let ageValue = null;
    if (ageTrimmed !== "") {
      const parsed = Number.parseInt(ageTrimmed, 10);
      if (!Number.isInteger(parsed) || parsed < 1 || parsed > 120) {
        setProfileStatus("error");
        setProfileMessage("Age must be a whole number between 1 and 120.");
        return;
      }
      ageValue = parsed;
    }

    try {
      await updateProfile({
        displayName: trimmedName === "" ? null : trimmedName,
        age: ageValue,
      });
      setProfileStatus("saved");
      setProfileMessage("Profile saved.");
    } catch (e) {
      setProfileStatus("error");
      setProfileMessage(e.message || "Unable to save profile.");
    }
  }

  return (
    <AppShell className="min-h-screen">
      <UserHeader title="My account" />

      <main className="mx-auto w-full max-w-5xl flex-1 px-4 py-8 md:px-8">
        <section aria-labelledby="profile-heading" className="mb-10">
          <h2
            id="profile-heading"
            className="font-subheading text-xl text-secondary-900"
          >
            Profile
          </h2>
          <p className="mt-1 font-body text-sm text-secondary-600">
            Update the name and age shown on your account. Username and email
            stay fixed for login.
          </p>

          <form
            onSubmit={handleSaveProfile}
            className="mt-4 max-w-md space-y-4 rounded-lg border border-secondary-100 bg-primary-surface p-4 shadow-sm"
          >
            {user ? (
              <p className="font-body text-sm text-secondary-600">
                Signed in as{" "}
                <span className="font-semibold text-secondary-900">
                  {user.id}
                </span>
                {user.email ? ` · ${user.email}` : null}
              </p>
            ) : null}

            <label className="block">
              <span className="font-body text-sm font-medium text-secondary-800">
                Display name
              </span>
              <input
                type="text"
                value={displayName}
                onChange={(event) => setDisplayName(event.target.value)}
                maxLength={128}
                autoComplete="name"
                className="mt-1 w-full rounded-md border border-secondary-200 bg-white px-3 py-2 font-body text-sm text-secondary-900 focus:border-accent focus:outline-none focus:ring-1 focus:ring-accent"
                placeholder="Name shown in the app"
              />
            </label>

            <label className="block">
              <span className="font-body text-sm font-medium text-secondary-800">
                Age
              </span>
              <input
                type="number"
                inputMode="numeric"
                min={1}
                max={120}
                value={age}
                onChange={(event) => setAge(event.target.value)}
                className="mt-1 w-full rounded-md border border-secondary-200 bg-white px-3 py-2 font-body text-sm text-secondary-900 focus:border-accent focus:outline-none focus:ring-1 focus:ring-accent"
                placeholder="Optional, 1–120"
              />
            </label>

            {profileMessage ? (
              <p
                role="status"
                className={`font-body text-sm ${
                  profileStatus === "error"
                    ? "text-red-700"
                    : "text-accent-700"
                }`}
              >
                {profileMessage}
              </p>
            ) : null}

            <button
              type="submit"
              disabled={profileStatus === "saving"}
              className="rounded-md bg-accent px-4 py-2 font-body text-sm font-semibold text-white hover:bg-accent-600 disabled:opacity-60"
            >
              {profileStatus === "saving" ? "Saving…" : "Save profile"}
            </button>
          </form>
        </section>

        <section aria-labelledby="results-heading">
          <h2
            id="results-heading"
            className="font-subheading text-xl text-secondary-900"
          >
            Past scan results
          </h2>
          <p className="mt-1 font-body text-sm text-secondary-600">
            Screening outputs stored for your account (iOS captures with body
            area). This is not a clinical diagnosis.{" "}
            <Link to="/scan" className="font-semibold text-accent hover:underline">
              Run a web screening
            </Link>{" "}
            (raw model only) or use the iOS app for AR capture.
          </p>

          {errorMessage ? (
            <p
              role="alert"
              className="mt-4 rounded-md bg-red-50 px-3 py-2 font-body text-sm text-red-800"
            >
              {errorMessage}
            </p>
          ) : null}

          <div className="mt-6 overflow-x-auto rounded-lg border border-secondary-100 bg-primary-surface shadow-sm">
            <table className="min-w-full divide-y divide-secondary-100 font-body text-sm">
              <thead className="bg-primary-50 text-left text-secondary-600">
                <tr>
                  <th scope="col" className="px-4 py-3 font-medium">
                    #
                  </th>
                  <th scope="col" className="px-4 py-3 font-medium">
                    Condition
                  </th>
                  <th scope="col" className="px-4 py-3 font-medium">
                    Code
                  </th>
                  <th scope="col" className="px-4 py-3 font-medium">
                    Confidence
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-secondary-100 text-secondary-800">
                {status === "loading" ? (
                  <tr>
                    <td colSpan={4} className="px-4 py-8 text-center text-secondary-500">
                      Loading…
                    </td>
                  </tr>
                ) : scans.length === 0 ? (
                  <tr>
                    <td colSpan={4} className="px-4 py-8 text-center text-secondary-500">
                      No scans yet. Use the AR-DermX iOS app with body-area
                      selection to save results here, or{" "}
                      <Link to="/scan" className="font-semibold text-accent hover:underline">
                        run a web screening
                      </Link>{" "}
                      (inference only).
                    </td>
                  </tr>
                ) : (
                  scans.map((row) => (
                    <tr key={row.id}>
                      <td className="px-4 py-3 tabular-nums">{row.id}</td>
                      <td className="px-4 py-3">{row.disease_name}</td>
                      <td className="px-4 py-3 text-secondary-600">
                        {row.disease_code}
                      </td>
                      <td className="px-4 py-3 tabular-nums">
                        {formatConfidence(row.confidence_score)}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </section>
      </main>
      <AppFooter compact />
    </AppShell>
  );
}
