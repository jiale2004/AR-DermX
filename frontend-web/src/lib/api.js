function defaultApiBaseUrl() {
  const { protocol, hostname } = window.location;
  if (hostname && hostname !== "localhost" && hostname !== "127.0.0.1") {
    return `${protocol}//${hostname}:8000`;
  }
  return "http://localhost:8000";
}

const BASE_URL = import.meta.env?.VITE_API_BASE_URL || defaultApiBaseUrl();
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

async function sendRequest(path, { method = "GET", headers = {}, body } = {}) {
  const response = await fetch(`${BASE_URL}${API_PREFIX}${path}`, {
    method,
    headers,
    body,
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

async function request(path, { method = "GET", body, token } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;

  return sendRequest(path, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });
}

async function requestMultipart(path, { method = "POST", formData, token } = {}) {
  const headers = {};
  if (token) headers.Authorization = `Bearer ${token}`;

  return sendRequest(path, { method, headers, body: formData });
}

async function requestBlob(path, { token } = {}) {
  const headers = {};
  if (token) headers.Authorization = `Bearer ${token}`;

  const response = await fetch(`${BASE_URL}${API_PREFIX}${path}`, {
    method: "GET",
    headers,
  });

  if (!response.ok) {
    const text = await response.text();
    const data = parseResponseBody(text);
    const message = formatApiMessage(
      data,
      `Request failed with status ${response.status}`,
    );
    const error = new Error(message);
    error.status = response.status;
    throw error;
  }

  return response.blob();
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
  updateProfile: (token, { displayName, age, sex, phone, city }) =>
    request("/me/profile", {
      method: "PATCH",
      token,
      body: {
        display_name: displayName,
        age,
        sex,
        phone,
        city,
      },
    }),
  getMyScans: (token) => request("/me/scans", { token }),
  getMyScan: (token, scanId) => request(`/me/scans/${scanId}`, { token }),
  getMyScanOriginalBlob: (token, scanId) =>
    requestBlob(`/me/scans/${scanId}/original`, { token }),
  getMyScanGradcamBlob: (token, scanId) =>
    requestBlob(`/me/scans/${scanId}/gradcam`, { token }),
  verifyScan: (token, file) => {
    const formData = new FormData();
    formData.append("image", file);
    return requestMultipart("/scans/verify", {
      method: "POST",
      formData,
      token,
    });
  },
  verifyDemoScan: (file) => {
    const formData = new FormData();
    formData.append("image", file);
    return requestMultipart("/scans/verify", {
      method: "POST",
      formData,
    });
  },
  getAdminStats: (token) => request("/admin/stats", { token }),
  getAdminUsers: (token) => request("/admin/users", { token }),
  getAdminDiseases: (token) => request("/admin/diseases", { token }),
  updateAdminDisease: (token, diseaseCode, payload) =>
    request(`/admin/diseases/${encodeURIComponent(diseaseCode)}`, {
      method: "PATCH",
      token,
      body: payload,
    }),
};

/** Normalise FastAPI verify response keys (aliases use spaces/parens). */
export function parseVerifyScanResponse(data) {
  if (!data || typeof data !== "object") {
    return null;
  }

  return {
    predictedLabel: data.predicted_label ?? "",
    confidencePercent: Number(
      data["confidence (%)"] ?? data.confidence_percent ?? data.confidence ?? 0,
    ),
    rawPredictedLabel: data.raw_predicted_label ?? "",
    rawConfidencePercent: Number(
      data["raw confidence (%)"] ??
        data.raw_confidence_percent ??
        data.raw_confidence ??
        0,
    ),
    anatomicalPriorApplied: Boolean(data.anatomical_prior_applied),
    lowConfidence: Boolean(data.low_confidence),
    diseaseCode: data.disease_code ?? null,
    bodyPart: data.body_part ?? "unspecified",
    topPredictions: Array.isArray(data.top_predictions) ? data.top_predictions : [],
    gradcamBase64:
      typeof data.gradcam_image_base64 === "string"
        ? data.gradcam_image_base64
        : null,
    modelReady: data.model_ready !== false,
    filename: data.filename ?? "",
  };
}
