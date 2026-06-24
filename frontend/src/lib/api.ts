/**
 * API layer — real HTTP calls to the Flask backend.
 *
 * The Vite dev server proxies /api/* to http://localhost:5000
 * so all fetch calls use relative paths.
 */

// ─── Token management ───────────────────────────────────────────────────────

const TOKEN_KEY = "cb_token";
const USER_KEY = "cb_current_user";

function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

function setToken(token: string) {
  localStorage.setItem(TOKEN_KEY, token);
}

function clearToken() {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
}

// ─── Fetch helper ────────────────────────────────────────────────────────────

async function apiFetch(path: string, opts: RequestInit = {}) {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(opts.headers as Record<string, string> || {}),
  };

  const token = getToken();
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(path, { ...opts, headers });

  if (!res.ok) {
    let errorMsg = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      errorMsg = body.error || body.msg || errorMsg;
    } catch { /* ignore */ }
    throw new Error(errorMsg);
  }

  return res.json();
}

// ─── Public API ──────────────────────────────────────────────────────────────

export const api = {
  // ── Auth ─────────────────────────────────────────────────────────────────

  register: async (userData: any) => {
    const body: any = {
      name: userData.name,
      email: userData.email,
      password: userData.password,
      phone: userData.phone || "00000000000",
      role: userData.role ?? "student",
    };

    // Student-specific fields
    if (userData.role === "student") {
      body.department = userData.department || "Undeclared";
      body.level = userData.level || 100;
    }

    // Provider-specific fields
    if (userData.role === "provider") {
      body.shopName = userData.shopName;
      body.location = userData.location;
      body.providerType = userData.providerType;
      body.bio = userData.bio;
    }

    const data = await apiFetch("/api/auth/register", {
      method: "POST",
      body: JSON.stringify(body),
    });

    setToken(data.token);
    localStorage.setItem(USER_KEY, JSON.stringify(data.user));

    return { user: data.user };
  },

  login: async (credentials: { email: string; password: string }) => {
    const data = await apiFetch("/api/auth/login", {
      method: "POST",
      body: JSON.stringify(credentials),
    });

    setToken(data.token);
    localStorage.setItem(USER_KEY, JSON.stringify(data.user));

    return { user: data.user };
  },

  logout: async () => {
    clearToken();
  },

  /** Restore session from localStorage (synchronous for initial load) */
  getSession: () => {
    try {
      const raw = localStorage.getItem(USER_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  },

  /** Verify session is still valid with the server */
  verifySession: async () => {
    const token = getToken();
    if (!token) return null;
    try {
      const data = await apiFetch("/api/auth/session");
      localStorage.setItem(USER_KEY, JSON.stringify(data.user));
      return data.user;
    } catch {
      clearToken();
      return null;
    }
  },

  // ── Providers ────────────────────────────────────────────────────────────

  getProviders: async (type?: string) => {
    const params = type ? `?type=${type}` : "";
    return apiFetch(`/api/providers${params}`);
  },

  getProvider: async (id: string | number) => {
    return apiFetch(`/api/providers/${id}`);
  },

  getProviderAvailability: async (id: string | number) => {
    return apiFetch(`/api/providers/${id}/availability`);
  },

  getProviderBookedSlots: async (id: string | number) => {
    return apiFetch(`/api/providers/${id}/booked-slots`);
  },

  getProviderServices: async (id: string | number) => {
    return apiFetch(`/api/providers/${id}/services`);
  },

  getProviderReviews: async (id: string | number) => {
    return apiFetch(`/api/providers/${id}/reviews`);
  },

  // ── Appointments ─────────────────────────────────────────────────────────

  getAppointments: async () => {
    return apiFetch("/api/appointments");
  },

  createAppointment: async (appointmentData: {
    providerId: number | string;
    serviceId: number | string;
    slotId: number | string;
    scheduledAt: string;
  }) => {
    return apiFetch("/api/appointments", {
      method: "POST",
      body: JSON.stringify(appointmentData),
    });
  },

  updateAppointmentStatus: async (id: string, status: string) => {
    return apiFetch(`/api/appointments/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
  },

  rescheduleAppointment: async (id: string, scheduledAt: string) => {
    return apiFetch(`/api/appointments/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ scheduledAt }),
    });
  },

  // ── Notifications ────────────────────────────────────────────────────────

  getNotifications: async () => {
    return apiFetch("/api/notifications");
  },

  markNotificationRead: async (id: string) => {
    return apiFetch(`/api/notifications/${id}/read`, { method: "PATCH" });
  },

  // ── Admin ────────────────────────────────────────────────────────────────

  getAdminStats: async () => {
    return apiFetch("/api/admin/stats");
  },

  approveProvider: async (providerId: number) => {
    return apiFetch(`/api/admin/providers/${providerId}/approve`, { method: "PATCH" });
  },

  rejectProvider: async (providerId: number) => {
    return apiFetch(`/api/admin/providers/${providerId}/reject`, { method: "PATCH" });
  },

  // ── Provider Portal ──────────────────────────────────────────────────────

  getProviderDashboard: async () => {
    return apiFetch("/api/provider/dashboard");
  },
};
