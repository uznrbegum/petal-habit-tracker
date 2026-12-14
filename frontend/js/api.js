// Central place for PETALS API requests and local MVP token handling.
const PetalsAPI = (() => {
  const TOKEN_KEY = "petals.tokens";

  function getTokens() {
    try { return JSON.parse(localStorage.getItem(TOKEN_KEY) || "null"); }
    catch { return null; }
  }

  function saveTokens(tokens) { localStorage.setItem(TOKEN_KEY, JSON.stringify(tokens)); }
  function clearTokens() { localStorage.removeItem(TOKEN_KEY); }

  async function request(path, options = {}, allowRefresh = true) {
    const tokens = getTokens();
    const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
    if (tokens?.access) headers.Authorization = `Bearer ${tokens.access}`;

    let response;
    try {
      response = await fetch(path, { ...options, headers });
    } catch {
      throw new Error("The PETALS server could not be reached. Check that it is running on port 8000.");
    }

    if (response.status === 401 && allowRefresh && tokens?.refresh && !path.includes("/auth/")) {
      try {
        const refreshResponse = await fetch("/api/auth/token/refresh/", {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ refresh: tokens.refresh }),
        });
        if (refreshResponse.ok) {
          const refreshed = await refreshResponse.json();
          saveTokens({ ...tokens, access: refreshed.access, refresh: refreshed.refresh || tokens.refresh });
          return request(path, options, false);
        }
      } catch { /* The original request below reports the authentication error. */ }
      clearTokens();
    }

    const data = response.status === 204 ? null : await response.json().catch(() => ({}));
    if (!response.ok) {
      const detail = data.detail || Object.values(data).flat().join(" ");
      if (response.status === 401) clearTokens();
      throw new Error(detail || "Something went wrong. Please try again.");
    }
    return data;
  }

  return {
    request, getTokens, saveTokens, clearTokens,
    register: (data) => request("/api/auth/register/", { method: "POST", body: JSON.stringify(data) }, false),
    login: (data) => request("/api/auth/token/", { method: "POST", body: JSON.stringify(data) }, false),
    me: () => request("/api/auth/me/"),
    dashboard: (date) => request(`/api/dashboard/?date=${encodeURIComponent(date)}`),
    createHabit: (data) => request("/api/habits/", { method: "POST", body: JSON.stringify(data) }),
    updateHabit: (id, data) => request(`/api/habits/${id}/`, { method: "PATCH", body: JSON.stringify(data) }),
    deleteHabit: (id) => request(`/api/habits/${id}/`, { method: "DELETE" }),
    createCompletion: (data) => request("/api/completions/", { method: "POST", body: JSON.stringify(data) }),
    updateCompletion: (id, data) => request(`/api/completions/${id}/`, { method: "PATCH", body: JSON.stringify(data) }),
    deleteCompletion: (id) => request(`/api/completions/${id}/`, { method: "DELETE" }),
  };
})();
