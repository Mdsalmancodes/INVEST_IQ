/**
 * Typed API client for auth endpoints — talks to Next.js BFF route handlers
 * (/api/bff/{login,refresh,logout}) so the httpOnly refresh-token cookie is
 * handled exclusively server-side and never touches browser JavaScript.
 *
 * CONCURRENCY & CROSS-TAB COORDINATION:
 * Refresh tokens are single-use and rotated on every call to /api/bff/refresh.
 * If two hooks or two browser tabs call /api/bff/refresh concurrently with the
 * same cookie, the second request would present an already-rotated token and
 * trigger server-side reuse detection (revoking all sessions). To prevent
 * rotation races:
 *   1. In-tab calls share a single `inFlightRefreshPromise` (single-flight).
 *   2. Cross-tab calls coordinate via `navigator.locks` (when available) and
 *      `BroadcastChannel("investiq_auth_sync")`, sharing the freshly rotated
 *      access token with sibling tabs instead of rotating a second time.
 */

import { getClientApiBaseUrl } from "./api-client-helpers";

export interface ApiErrorPayload {
  success: false;
  error: { code: string; message: string; details?: Record<string, unknown> };
  meta: { timestamp?: string; requestId?: string };
}

export class ApiError extends Error {
  constructor(
    public readonly code: string,
    message: string,
    public readonly status: number,
    public readonly endpoint?: string,
    public readonly details?: unknown,
    public readonly retryAfterSeconds?: number
  ) {
    super(message);
    this.name = "ApiError";
  }
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
}

export interface RegisterResponse {
  user_id: string;
  email: string;
  message: string;
}

export interface MessageResponse {
  message: string;
}

type AuthSyncMessage =
  | { type: "TOKEN_REFRESHED"; accessToken: string; timestamp: number }
  | { type: "LOGOUT"; timestamp: number };

const AUTH_SYNC_CHANNEL_NAME = "investiq_auth_sync";
const REFRESH_LOCK_NAME = "investiq_refresh_token_lock";
const RECENT_REFRESH_WINDOW_MS = 4_000;

let inFlightRefreshPromise: Promise<LoginResponse> | null = null;
let lastRefreshedToken: { accessToken: string; timestamp: number } | null = null;
let syncChannel: BroadcastChannel | null = null;

function getSyncChannel(): BroadcastChannel | null {
  if (typeof window === "undefined" || typeof BroadcastChannel === "undefined") {
    return null;
  }
  if (!syncChannel) {
    syncChannel = new BroadcastChannel(AUTH_SYNC_CHANNEL_NAME);
    syncChannel.addEventListener("message", (event: MessageEvent<AuthSyncMessage>) => {
      const msg = event.data;
      if (!msg || typeof msg !== "object") return;
      if (msg.type === "TOKEN_REFRESHED" && typeof msg.accessToken === "string") {
        lastRefreshedToken = { accessToken: msg.accessToken, timestamp: msg.timestamp };
      } else if (msg.type === "LOGOUT") {
        lastRefreshedToken = null;
      }
    });
  }
  return syncChannel;
}

function broadcastAuthSync(message: AuthSyncMessage): void {
  try {
    getSyncChannel()?.postMessage(message);
  } catch {
    // Ignore BroadcastChannel errors in restricted environments.
  }
}

export function subscribeAuthSync(handlers: {
  onTokenRefreshed: (accessToken: string) => void;
  onLogout: () => void;
}): () => void {
  const channel = getSyncChannel();
  if (!channel) {
    return () => {};
  }
  const listener = (event: MessageEvent<AuthSyncMessage>) => {
    const msg = event.data;
    if (!msg || typeof msg !== "object") return;
    if (msg.type === "TOKEN_REFRESHED" && typeof msg.accessToken === "string") {
      handlers.onTokenRefreshed(msg.accessToken);
    } else if (msg.type === "LOGOUT") {
      handlers.onLogout();
    }
  };
  channel.addEventListener("message", listener);
  return () => {
    channel.removeEventListener("message", listener);
  };
}

export function __resetRefreshCoordinatorForTests(): void {
  inFlightRefreshPromise = null;
  lastRefreshedToken = null;
}

async function parseResponseBody(response: Response): Promise<unknown> {
  const rawText = await response.text();
  if (!rawText) return null;
  try {
    return JSON.parse(rawText);
  } catch {
    return null;
  }
}

function buildHttpApiError(response: Response, body: unknown, path: string): ApiError {
  const record = body && typeof body === "object" ? (body as Record<string, unknown>) : null;
  const nestedError =
    record?.error && typeof record.error === "object"
      ? (record.error as { code?: unknown; message?: unknown })
      : null;

  let detail =
    typeof record?.detail === "string"
      ? record.detail
      : typeof nestedError?.message === "string"
      ? nestedError.message
      : "";

  if (!detail) {
    if (response.status >= 500) {
      detail = `Authentication service temporarily unavailable (HTTP ${response.status}). Please try again.`;
    } else if (response.status === 429) {
      detail = "Too many attempts. Please wait a moment and try again.";
    } else {
      detail = response.statusText || "Request failed";
    }
  }

  const code =
    typeof nestedError?.code === "string"
      ? nestedError.code
      : response.status >= 500
      ? "SERVER_ERROR"
      : response.status === 429
      ? "RATE_LIMITED"
      : "REQUEST_FAILED";

  const retryAfterHeader = response.headers.get("retry-after");
  const parsedRetryAfter = retryAfterHeader ? Number.parseInt(retryAfterHeader, 10) : NaN;
  const retryAfterSeconds = Number.isFinite(parsedRetryAfter) && parsedRetryAfter > 0
    ? parsedRetryAfter
    : undefined;

  return new ApiError(code, detail, response.status, path, body, retryAfterSeconds);
}

async function request<TResponse>(
  path: string,
  options: RequestInit & { accessToken?: string } = {}
): Promise<TResponse> {
  const { accessToken, headers, ...rest } = options;
  let response: Response;
  try {
    response = await fetch(`${getClientApiBaseUrl()}${path}`, {
      ...rest,
      headers: {
        "Content-Type": "application/json",
        ...(accessToken ? { Authorization: `Bearer ${accessToken}` } : {}),
        ...headers,
      },
    });
  } catch {
    throw new ApiError(
      "NETWORK_ERROR",
      "Unable to reach the server. Please check your internet connection and try again.",
      0,
      path
    );
  }

  if (response.status === 204) {
    return undefined as TResponse;
  }

  const body = await parseResponseBody(response);

  if (!response.ok) {
    throw buildHttpApiError(response, body, path);
  }

  return body as TResponse;
}

async function bffRequest<TResponse>(
  path: string,
  options: RequestInit & { accessToken?: string } = {}
): Promise<TResponse> {
  const { accessToken, headers, ...rest } = options;
  let response: Response;
  try {
    response = await fetch(path, {
      ...rest,
      credentials: "include",
      headers: {
        "Content-Type": "application/json",
        ...(accessToken ? { Authorization: `Bearer ${accessToken}` } : {}),
        ...headers,
      },
    });
  } catch {
    throw new ApiError(
      "NETWORK_ERROR",
      "Unable to reach the authentication server. Please check your internet connection and try again.",
      0,
      path
    );
  }

  if (response.status === 204) {
    return undefined as TResponse;
  }

  const body = await parseResponseBody(response);

  if (!response.ok) {
    throw buildHttpApiError(response, body, path);
  }

  return body as TResponse;
}

async function executeCoordinatedRefresh(): Promise<LoginResponse> {
  const runRefresh = async (): Promise<LoginResponse> => {
    // If another tab or concurrent caller just refreshed moments ago,
    // reuse that rotated access token rather than re-sending the old cookie.
    if (
      lastRefreshedToken &&
      Date.now() - lastRefreshedToken.timestamp < RECENT_REFRESH_WINDOW_MS
    ) {
      return {
        access_token: lastRefreshedToken.accessToken,
        token_type: "bearer",
      };
    }

    const result = await bffRequest<LoginResponse>("/api/bff/refresh", { method: "POST" });
    const now = Date.now();
    lastRefreshedToken = { accessToken: result.access_token, timestamp: now };
    broadcastAuthSync({
      type: "TOKEN_REFRESHED",
      accessToken: result.access_token,
      timestamp: now,
    });
    return result;
  };

  if (
    typeof navigator !== "undefined" &&
    navigator.locks &&
    typeof navigator.locks.request === "function"
  ) {
    return navigator.locks.request(REFRESH_LOCK_NAME, runRefresh);
  }
  return runRefresh();
}

export const authApi = {
  register: (payload: { email: string; password: string; full_name: string }) =>
    request<RegisterResponse>("/api/v1/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  login: async (payload: { email: string; password: string }) => {
    const result = await bffRequest<LoginResponse>("/api/bff/login", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    const now = Date.now();
    lastRefreshedToken = { accessToken: result.access_token, timestamp: now };
    broadcastAuthSync({
      type: "TOKEN_REFRESHED",
      accessToken: result.access_token,
      timestamp: now,
    });
    return result;
  },

  refreshAccessToken: (): Promise<LoginResponse> => {
    if (inFlightRefreshPromise) {
      return inFlightRefreshPromise;
    }
    inFlightRefreshPromise = executeCoordinatedRefresh().finally(() => {
      inFlightRefreshPromise = null;
    });
    return inFlightRefreshPromise;
  },

  logoutCurrentSession: async (accessToken: string) => {
    lastRefreshedToken = null;
    broadcastAuthSync({ type: "LOGOUT", timestamp: Date.now() });
    await bffRequest<undefined>("/api/bff/logout", {
      method: "POST",
      accessToken,
    });
  },

  requestPasswordReset: (email: string) =>
    request<MessageResponse>("/api/v1/auth/request-password-reset", {
      method: "POST",
      body: JSON.stringify({ email }),
    }),

  resetPassword: (payload: { token: string; new_password: string }) =>
    request<MessageResponse>("/api/v1/auth/reset-password", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  requestEmailVerification: (email: string) =>
    request<MessageResponse>("/api/v1/auth/request-email-verification", {
      method: "POST",
      body: JSON.stringify({ email }),
    }),

  resendVerificationEmail: (email: string) =>
    request<MessageResponse>("/api/v1/auth/resend-verification", {
      method: "POST",
      body: JSON.stringify({ email }),
    }),

  verifyEmail: (token: string) =>
    request<MessageResponse>("/api/v1/auth/verify-email", {
      method: "POST",
      body: JSON.stringify({ token }),
    }),
};
