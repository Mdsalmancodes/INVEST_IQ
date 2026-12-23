/**
 * Shared HTTP-client helpers extracted from the identical `authorizedRequest`/
 * `buildQueryString` implementations that were previously duplicated
 * verbatim across lib/portfolio-api.ts, lib/ai-api.ts, lib/watchlist-api.ts,
 * lib/alerts-api.ts, and lib/notifications-api.ts (with lib/market-data-api.ts
 * duplicating an unauthenticated variant, `publicRequest`, plus its own
 * `buildQueryString`). Consolidated here per the production audit's dead-
 * code/duplication finding — behavior is preserved exactly: same bearer-
 * token read from useAuthStore, same 204-as-undefined short-circuit, same
 * dual error-shape handling (FastAPI's plain `{detail}` vs. this backend's
 * structured `{success:false,error:{code,message}}`), same query-string
 * building (now a single implementation that is a strict superset of every
 * prior call site's param-value union: string | number | boolean | string[]).
 */

import { useAuthStore } from "../store/auth-store";
import { ApiError, authApi } from "./auth-api";

export const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

/**
 * Resolves the API base URL for browser requests.
 * - When accessed via a single-origin reverse proxy (e.g., Cloudflare Quick Tunnel
 *   HTTPS hostname or local gateway on port 8080), returns "" (same-origin relative URLs)
 *   so browsers never attempt to contact localhost:8000 directly.
 * - When accessed directly on local Next.js (:3000), uses NEXT_PUBLIC_API_BASE_URL.
 */
export function getClientApiBaseUrl(): string {
  if (typeof window !== "undefined") {
    const host = window.location.hostname;
    const port = window.location.port;
    const isDirectLocalNext =
      (host === "localhost" || host === "127.0.0.1") && (port === "3000" || port === "3001");
    if (!isDirectLocalNext) {
      return "";
    }
  }
  return API_BASE_URL;
}

async function parseErrorAndThrow(response: Response, path?: string): Promise<never> {
  let body: unknown = null;
  try {
    body = await response.json();
  } catch {
    // Non-JSON response
  }

  const record = body && typeof body === "object" ? (body as Record<string, unknown>) : null;

  let detail = "";
  if (typeof record?.detail === "string") {
    detail = record.detail;
  } else if (Array.isArray(record?.detail)) {
    detail = record.detail.map((e: { msg?: string }) => e?.msg || JSON.stringify(e)).join("; ");
  } else if (typeof record?.error === "string") {
    detail = record.error;
    if (typeof record?.details === "string") {
      detail += `: ${record.details}`;
    }
  } else if (record?.error && typeof record.error === "object" && "message" in record.error) {
    detail = String((record.error as { message: unknown }).message);
  } else if (typeof record?.message === "string") {
    detail = record.message;
  }

  if (!detail) {
    detail = response.statusText || "Request failed";
  }

  const code =
    record?.error && typeof record.error === "object" && "code" in record.error
      ? String((record.error as { code: unknown }).code)
      : record?.code
      ? String(record.code)
      : "REQUEST_FAILED";

  const isDev = process.env.NODE_ENV === "development";
  const message = isDev && path ? `[HTTP ${response.status}] ${path} — ${detail}` : detail;

  throw new ApiError(code, message, response.status, path, body);
}

/**
 * For endpoints that require a bearer access token (every private,
 * per-user resource — portfolios, watchlists, alerts, notifications, AI).
 */
export async function authorizedRequest<TResponse>(
  path: string,
  options: RequestInit = {}
): Promise<TResponse> {
  const accessToken = useAuthStore.getState().accessToken;
  if (!accessToken) {
    throw new ApiError("NOT_AUTHENTICATED", "No active session", 401, path);
  }

  const doFetch = (token: string) =>
    fetch(`${getClientApiBaseUrl()}${path}`, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
        ...options.headers,
      },
    });

  let response = await doFetch(accessToken);

  if (response.status === 401 && typeof authApi?.refreshAccessToken === "function") {
    try {
      const refreshed = await authApi.refreshAccessToken();
      useAuthStore.getState().setAccessToken(refreshed.access_token);
      response = await doFetch(refreshed.access_token);
    } catch {
      useAuthStore.getState().clearSession();
    }
  }

  if (response.status === 204) {
    return undefined as TResponse;
  }

  if (!response.ok) {
    return parseErrorAndThrow(response, path);
  }

  return (await response.json()) as TResponse;
}

/**
 * For endpoints that are public reference data and never require
 * authentication (market data only, per its backend router's disclosed
 * design decision).
 */
export async function publicRequest<TResponse>(
  path: string,
  options: RequestInit = {}
): Promise<TResponse> {
  const response = await fetch(`${getClientApiBaseUrl()}${path}`, {
    ...options,
    headers: { "Content-Type": "application/json", ...options.headers },
  });

  if (!response.ok) {
    return parseErrorAndThrow(response, path);
  }

  return (await response.json()) as TResponse;
}

/**
 * Builds a `?key=value&...` query string, skipping undefined values and
 * expanding array values into repeated `key=item` params (matching
 * lib/portfolio-api.ts's prior array-handling behavior for e.g.
 * transaction `type` filters) — a strict superset of every prior
 * per-file buildQueryString's narrower param-value union.
 */
export function buildQueryString(
  params: Record<string, string | number | boolean | string[] | undefined>
): string {
  const searchParams = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value === undefined) continue;
    if (Array.isArray(value)) {
      for (const item of value) searchParams.append(key, item);
    } else {
      searchParams.append(key, String(value));
    }
  }
  const query = searchParams.toString();
  return query ? `?${query}` : "";
}
