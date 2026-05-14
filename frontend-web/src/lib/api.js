function defaultApiBaseUrl() {
  const { protocol, hostname } = window.location;
  if (hostname && hostname !== "localhost" && hostname !== "127.0.0.1") {
    return `${protocol}//${hostname}:8000`;
  }
  return "http://localhost:8000";
}

const BASE_URL = import.meta.env.VITE_API_BASE_URL || defaultApiBaseUrl();
const API_PREFIX = "/api/v1";

export const TOKEN_STORAGE_KEY = "ardermx.adminToken";

export function getStoredToken() {
  return localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function storeToken(token) {
  if (token) {
    localStorage.setItem(TOKEN_STORAGE_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_STORAGE_KEY);
  }
}

function parseResponseBody(text) {
  if (!text) return null;
  try {
    return JSON.parse(text);
  } catch {
    return text;
  }
}

function formatApiMessage(data, fallback) {
  if (!data) return fallback;
  if (typeof data === "string") return data;
  const detail = data.detail || data.message;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail) && detail.length > 0) {
    return detail
      .map((item) => {
        if (typeof item === "string") return item;
        const path = Array.isArray(item.loc) ? item.loc.join(".") : item.loc;
        return [path, item.msg].filter(Boolean).join(": ");
      })
      .join("; ");
  }
  return fallback;
}

async function request(path, { method = "GET", body, token } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;

  const response = await fetch(`${BASE_URL}${API_PREFIX}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  const text = await response.text();
  const data = parseResponseBody(text);

  if (!response.ok) {
    const message = formatApiMessage(
      data,
      `Request failed with status ${response.status}`,
    );
    const error = new Error(message);
    error.status = response.status;
    throw error;
  }
  return data;
}

export const api = {
  login: (loginBody) =>
    request("/auth/login", {
      method: "POST",
      body: loginBody,
    }),
  register: (username, email, password) =>
    request("/auth/register", {
      method: "POST",
      body: { username, email, password },
    }),
  forgotPassword: (email) =>
    request("/auth/forgot-password", {
      method: "POST",
      body: { email },
    }),
  resetPassword: (token, newPassword) =>
    request("/auth/reset-password", {
      method: "POST",
      body: { token, new_password: newPassword },
    }),
  me: (token) => request("/auth/me", { token }),
  getMyScans: (token) => request("/me/scans", { token }),
  getAdminStats: (token) => request("/admin/stats", { token }),
  getAdminUsers: (token) => request("/admin/users", { token }),
};
