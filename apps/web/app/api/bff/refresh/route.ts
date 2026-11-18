import { cookies } from "next/headers";
import { NextResponse } from "next/server";

const CORE_API_BASE_URL =
  process.env.CORE_API_INTERNAL_URL ??
  process.env.NEXT_PUBLIC_API_BASE_URL ??
  "http://localhost:8000";
const REFRESH_TOKEN_COOKIE_NAME = "investiq_refresh_token";
const REFRESH_TOKEN_COOKIE_MAX_AGE_SECONDS = 30 * 24 * 60 * 60;

function isHttpsRequest(request: Request): boolean {
  const forwardedProto = request.headers.get("x-forwarded-proto") ?? "";
  const firstProto = forwardedProto.split(",")[0]?.trim().toLowerCase();
  return firstProto === "https" || request.url.startsWith("https://");
}

function buildForwardedHeaders(request: Request): Record<string, string> {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  const passthrough = [
    "user-agent",
    "x-forwarded-for",
    "x-real-ip",
    "cf-connecting-ip",
    "x-forwarded-proto",
    "x-forwarded-host",
  ] as const;
  for (const name of passthrough) {
    const value = request.headers.get(name);
    if (value) headers[name] = value;
  }
  return headers;
}

export async function POST(request: Request): Promise<NextResponse> {
  const cookieStore = await cookies();
  const refreshToken = cookieStore.get(REFRESH_TOKEN_COOKIE_NAME)?.value;

  if (!refreshToken) {
    return NextResponse.json(
      {
        success: false,
        error: { code: "NO_REFRESH_TOKEN", message: "No active session to refresh" },
      },
      { status: 401 }
    );
  }

  let coreApiResponse: Response;
  try {
    coreApiResponse = await fetch(`${CORE_API_BASE_URL}/api/v1/auth/refresh`, {
      method: "POST",
      headers: buildForwardedHeaders(request),
      body: JSON.stringify({ refresh_token: refreshToken }),
    });
  } catch {
    return NextResponse.json(
      {
        success: false,
        error: {
          code: "UPSTREAM_UNAVAILABLE",
          message: "Authentication service is temporarily unreachable.",
        },
      },
      { status: 502 }
    );
  }

  const responseBody = await coreApiResponse.text();

  if (!coreApiResponse.ok) {
    const response = new NextResponse(responseBody, {
      status: coreApiResponse.status,
      headers: { "Content-Type": "application/json" },
    });
    // Only clear the cookie on definitive auth rejection (401/403), NOT on
    // transient 5xx proxy outages so users aren't logged out by a brief blip.
    if (coreApiResponse.status === 401 || coreApiResponse.status === 403) {
      response.cookies.delete(REFRESH_TOKEN_COOKIE_NAME);
    }
    return response;
  }

  const parsed = JSON.parse(responseBody) as {
    access_token: string;
    refresh_token: string;
    token_type: string;
  };

  const response = NextResponse.json({
    access_token: parsed.access_token,
    token_type: parsed.token_type,
  });

  response.cookies.set(REFRESH_TOKEN_COOKIE_NAME, parsed.refresh_token, {
    httpOnly: true,
    secure: isHttpsRequest(request),
    sameSite: "strict",
    path: "/",
    maxAge: REFRESH_TOKEN_COOKIE_MAX_AGE_SECONDS,
  });

  return response;
}
