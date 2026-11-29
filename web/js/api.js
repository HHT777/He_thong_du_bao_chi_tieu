import { t } from "./i18n/vi.js";
import { store } from "./store.js";
import { showToast } from "./components/toast.js";

export class ApiError extends Error {
  constructor(status, code, message) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

export async function request(path, { method = "GET", body, silent = false } = {}) {
  const token = store.getState().token;
  const headers = { Accept: "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;
  if (body !== undefined) headers["Content-Type"] = "application/json";
  try {
    const response = await fetch(path, {
      method, headers, body: body === undefined ? undefined : JSON.stringify(body), credentials: "same-origin",
    });
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) {
      const message = response.status === 429 ? t("rateLimited") : (payload.message || t("requestFailed"));
      const error = new ApiError(response.status, payload.code || "request_failed", message);
      if (response.status === 401 && !path.startsWith("/api/auth/")) {
        store.setState({ token: null, user: null, selectedPeriodId: null });
        if (location.hash !== "#/login") location.hash = "#/login";
        showToast(t("sessionExpired"), "danger");
      } else if (!silent) showToast(error.message, "danger");
      throw error;
    }
    return payload;
  } catch (error) {
    if (!(error instanceof ApiError)) {
      if (!silent) showToast(t("networkError"), "danger");
      throw new ApiError(0, "network_error", t("networkError"));
    }
    throw error;
  }
}

export const api = {
  get: (path, options) => request(path, options),
  post: (path, body, options) => request(path, { ...options, method: "POST", body }),
  patch: (path, body, options) => request(path, { ...options, method: "PATCH", body }),
  delete: (path, body, options) => request(path, { ...options, method: "DELETE", body }),
};
