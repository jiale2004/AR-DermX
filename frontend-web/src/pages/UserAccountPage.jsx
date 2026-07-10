import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import AppFooter from "../components/AppFooter.jsx";
import AppShell from "../components/AppShell.jsx";
import UserHeader from "../components/UserHeader.jsx";
import UserScanDetailPanel from "../components/UserScanDetailPanel.jsx";
import { api } from "../lib/api.js";
import { useAuth } from "../lib/auth.jsx";

const SEX_OPTIONS = [
  { value: "", label: "Not set" },
  { value: "female", label: "Female" },
  { value: "male", label: "Male" },
  { value: "other", label: "Other" },
  { value: "prefer_not_to_say", label: "Prefer not to say" },
];

const PROFILE_INPUT_CLASS = "figma-input mt-1";

function formatConfidence(value) {
  if (typeof value !== "number" || Number.isNaN(value)) return "—";
  return `${(value * 100).toFixed(1)}%`;
}

export default function UserAccountPage() {
  const { token, user, updateProfile } = useAuth();
  const [scans, setScans] = useState([]);
  const [selectedScan, setSelectedScan] = useState(null);
  const [status, setStatus] = useState("loading");
  const [errorMessage, setErrorMessage] = useState("");

  const [displayName, setDisplayName] = useState("");
  const [age, setAge] = useState("");
  const [sex, setSex] = useState("");
  const [phone, setPhone] = useState("");
  const [city, setCity] = useState("");
  const [profileStatus, setProfileStatus] = useState("idle");
  const [profileMessage, setProfileMessage] = useState("");

  useEffect(() => {
    document.title = "AR-DermX — My results";
  }, []);

  useEffect(() => {
    if (!user) return;
    setDisplayName(user.display_name ?? "");
    setAge(user.age != null ? String(user.age) : "");
    setSex(user.sex ?? "");
    setPhone(user.phone ?? "");
    setCity(user.city ?? "");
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
    if (typeof document !== "undefined" && document.activeElement instanceof HTMLElement) {
      document.activeElement.blur();
    }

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

    const phoneTrimmed = phone.trim();
    const cityTrimmed = city.trim();

    try {
      await updateProfile({
        displayName: trimmedName === "" ? null : trimmedName,
        age: ageValue,
        sex: sex === "" ? null : sex,
        phone: phoneTrimmed === "" ? null : phoneTrimmed,
        city: cityTrimmed === "" ? null : cityTrimmed,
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

      <main className="figma-page-content mx-auto w-full max-w-5xl flex-1 px-4 py-8 md:px-8">
        <section aria-labelledby="profile-heading" className="mb-10">
          <h2
            id="profile-heading"
            className="font-subheading text-xl font-bold text-figma-navy"
          >
            Profile
          </h2>
          <p className="mt-1 font-body text-sm text-figma-lavender">
            Optional details for your account. Username and email stay fixed for
            login.
          </p>

          <form
            onSubmit={handleSaveProfile}
            className="figma-panel mt-4 max-w-md space-y-4 p-4"
          >
            {user ? (
              <p className="font-body text-sm text-figma-lavender">
                Signed in as{" "}
                <span className="font-semibold text-figma-navy">
                  {user.id}
                </span>
                {user.email ? ` · ${user.email}` : null}
              </p>
            ) : null}

            <label className="block">
              <span className="font-body text-sm font-medium text-figma-navy">
                Display name
              </span>
              <input
                type="text"
                value={displayName}
                onChange={(event) => setDisplayName(event.target.value)}
                maxLength={128}
                autoComplete="name"
                className={PROFILE_INPUT_CLASS}
                placeholder="Name shown in the app"
              />
            </label>

            <label className="block">
              <span className="font-body text-sm font-medium text-figma-navy">
                Age
              </span>
              <input
                type="number"
                inputMode="numeric"
                min={1}
                max={120}
                value={age}
                onChange={(event) => setAge(event.target.value)}
                className={PROFILE_INPUT_CLASS}
                placeholder="Optional, 1–120"
              />
            </label>

            <label className="block">
              <span className="font-body text-sm font-medium text-figma-navy">
                Sex
              </span>
              <select
                value={sex}
                onChange={(event) => setSex(event.target.value)}
                className={PROFILE_INPUT_CLASS}
              >
                {SEX_OPTIONS.map((option) => (
                  <option key={option.value || "unset"} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            </label>

            <label className="block">
              <span className="font-body text-sm font-medium text-figma-navy">
                Phone
              </span>
              <input
                type="tel"
                value={phone}
                onChange={(event) => setPhone(event.target.value)}
                maxLength={32}
                autoComplete="tel"
                className={PROFILE_INPUT_CLASS}
                placeholder="Optional contact number"
              />
            </label>

            <label className="block">
              <span className="font-body text-sm font-medium text-figma-navy">
                City
              </span>
              <input
                type="text"
                value={city}
                onChange={(event) => setCity(event.target.value)}
                maxLength={128}
                autoComplete="address-level2"
                className={PROFILE_INPUT_CLASS}
                placeholder="Optional city or locality"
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
              className="btn-accent px-4 py-2 text-sm"
            >
              {profileStatus === "saving" ? "Saving…" : "Save profile"}
            </button>
          </form>
        </section>

        <section aria-labelledby="results-heading">
          <h2
            id="results-heading"
            className="font-subheading text-2xl font-bold text-figma-navy"
          >
            Past scan results
          </h2>
          <p className="mt-1 font-body text-sm text-figma-lavender">
            Screening outputs stored for your user id. Not a clinical diagnosis.{" "}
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

          <div className="figma-table-panel mt-6">
            <table className="min-w-full divide-y divide-figma-lavender/40 font-body text-sm">
              <thead className="text-left text-figma-lavender">
                <tr>
                  <th scope="col" className="px-4 py-3 text-[13px] font-semibold">
                    #
                  </th>
                  <th scope="col" className="px-4 py-3 text-[13px] font-semibold">
                    Disease
                  </th>
                  <th scope="col" className="px-4 py-3 text-[13px] font-semibold">
                    Code
                  </th>
                  <th scope="col" className="px-4 py-3 text-[13px] font-semibold">
                    Confidence
                  </th>
                  <th scope="col" className="px-4 py-3 text-[13px] font-semibold">
                    Media
                  </th>
                  <th scope="col" className="px-4 py-3 text-[13px] font-semibold">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-figma-lavender/30 text-figma-navy">
                {status === "loading" ? (
                  <tr>
                    <td colSpan={6} className="px-4 py-8 text-center text-figma-lavender">
                      Loading…
                    </td>
                  </tr>
                ) : scans.length === 0 ? (
                  <tr>
                    <td colSpan={6} className="px-4 py-8 text-center text-figma-lavender">
                      No scans yet. Use the AR-DermX iOS app or{" "}
                      <Link to="/scan" className="font-semibold text-accent hover:underline">
                        run a web screening
                      </Link>{" "}
                      while signed in to save results with media.
                    </td>
                  </tr>
                ) : (
                  scans.map((row) => (
                    <tr key={row.id}>
                      <td className="px-4 py-3 tabular-nums">{row.id}</td>
                      <td className="px-4 py-3">{row.disease_name}</td>
                      <td className="px-4 py-3 text-figma-lavender">
                        {row.disease_code}
                      </td>
                      <td className="px-4 py-3 tabular-nums">
                        {formatConfidence(row.confidence_score)}
                      </td>
                      <td className="px-4 py-3 text-figma-lavender">
                        {row.has_original_image || row.has_gradcam
                          ? "Available"
                          : "None"}
                      </td>
                      <td className="px-4 py-3">
                        <button
                          type="button"
                          className="font-semibold text-accent hover:underline"
                          onClick={() => setSelectedScan(row)}
                        >
                          View / export
                        </button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>

          {selectedScan ? (
            <UserScanDetailPanel
              token={token}
              scan={selectedScan}
              onClose={() => setSelectedScan(null)}
            />
          ) : null}

          <div className="mt-6 flex flex-wrap gap-3">
            <Link to="/disease-info" className="btn-figma-secondary min-h-10 px-6">
              Disease info
            </Link>
            {user?.is_sysadmin ? (
              <Link to="/admin" className="btn-figma-secondary min-h-10 px-6">
                Admin console
              </Link>
            ) : null}
          </div>
        </section>
      </main>
      <AppFooter compact />
    </AppShell>
  );
}
