import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { __resetRefreshCoordinatorForTests, authApi } from "./auth-api";

describe("authApi refresh coordinator", () => {
  beforeEach(() => {
    __resetRefreshCoordinatorForTests();
    vi.restoreAllMocks();
  });

  afterEach(() => {
    __resetRefreshCoordinatorForTests();
    vi.unstubAllGlobals();
  });

  it("deduplicates concurrent refreshAccessToken calls into a single BFF POST", async () => {
    let resolveFetch: ((value: Response) => void) | undefined;
    const fetchMock = vi.fn().mockImplementation(
      () =>
        new Promise<Response>((resolve) => {
          resolveFetch = resolve;
        })
    );
    vi.stubGlobal("fetch", fetchMock);

    const p1 = authApi.refreshAccessToken();
    const p2 = authApi.refreshAccessToken();
    const p3 = authApi.refreshAccessToken();

    expect(fetchMock).toHaveBeenCalledTimes(1);

    if (!resolveFetch) {
      throw new Error("Expected fetch resolver to be assigned");
    }
    (resolveFetch as (value: Response) => void)(
      new Response(JSON.stringify({ access_token: "fresh-token-1", token_type: "bearer" }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      })
    );

    const [r1, r2, r3] = await Promise.all([p1, p2, p3]);
    expect(r1.access_token).toBe("fresh-token-1");
    expect(r2.access_token).toBe("fresh-token-1");
    expect(r3.access_token).toBe("fresh-token-1");
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });

  it("reuses a freshly rotated token within the coordination window without re-rotating", async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ access_token: "fresh-token-2", token_type: "bearer" }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      })
    );
    vi.stubGlobal("fetch", fetchMock);

    const first = await authApi.refreshAccessToken();
    const second = await authApi.refreshAccessToken();

    expect(first.access_token).toBe("fresh-token-2");
    expect(second.access_token).toBe("fresh-token-2");
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });
});
