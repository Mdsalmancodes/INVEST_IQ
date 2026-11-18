import { act, renderHook } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { authApi } from "../../../lib/auth-api";
import { useAuthStore } from "../../../store/auth-store";
import {
  __resetRealtimeSingletonForTests,
  useRealtimeConnection,
} from "./useRealtimeConnection";

class FakeWebSocket {
  static instances: FakeWebSocket[] = [];
  static OPEN = 1;
  static CLOSED = 3;

  url: string;
  readyState = 0;
  sent: string[] = [];
  onopen: (() => void) | null = null;
  onmessage: ((event: { data: string }) => void) | null = null;
  onclose: ((event?: { code?: number; reason?: string }) => void) | null = null;
  onerror: (() => void) | null = null;

  constructor(url: string) {
    this.url = url;
    FakeWebSocket.instances.push(this);
  }

  send(data: string): void {
    this.sent.push(data);
  }

  close(code = 1000, reason = ""): void {
    this.readyState = FakeWebSocket.CLOSED;
    this.onclose?.({ code, reason });
  }

  simulateOpen(): void {
    this.readyState = FakeWebSocket.OPEN;
    this.onopen?.();
  }

  simulateMessage(payload: unknown): void {
    this.onmessage?.({ data: JSON.stringify(payload) });
  }

  simulateClose(code = 1006, reason = ""): void {
    this.readyState = FakeWebSocket.CLOSED;
    this.onclose?.({ code, reason });
  }
}

function makeToken(offsetSeconds = 15 * 60, jti = "jti-1"): string {
  const base64UrlEncode = (input: string) =>
    btoa(input).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  const header = base64UrlEncode(JSON.stringify({ alg: "HS256", typ: "JWT" }));
  const exp = Math.floor(Date.now() / 1000) + offsetSeconds;
  const body = base64UrlEncode(JSON.stringify({ sub: "u1", role: "user", exp, jti }));
  return `${header}.${body}.fake-signature`;
}

function getSocketAt(index: number): FakeWebSocket {
  const socket = FakeWebSocket.instances[index];
  if (!socket) throw new Error(`Expected a FakeWebSocket instance at index ${index}`);
  return socket;
}

describe("useRealtimeConnection", () => {
  beforeEach(() => {
    vi.useFakeTimers();
    FakeWebSocket.instances = [];
    vi.stubGlobal("WebSocket", FakeWebSocket);
    __resetRealtimeSingletonForTests();
    useAuthStore.getState().clearSession();
    vi.restoreAllMocks();
  });

  afterEach(() => {
    __resetRealtimeSingletonForTests();
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  it("reports offline when not authenticated and does not open a socket", () => {
    const { result } = renderHook(() => useRealtimeConnection());

    expect(result.current.connectionState).toBe("offline");
    expect(FakeWebSocket.instances).toHaveLength(0);
  });

  it("connects via first-frame auth without placing the JWT in the WebSocket URL", () => {
    const token = makeToken();
    act(() => useAuthStore.getState().setAccessToken(token));
    const { result } = renderHook(() => useRealtimeConnection());

    expect(result.current.connectionState).toBe("connecting");
    const url = getSocketAt(0).url;
    expect(url).toContain("/api/v1/realtime/ws?auth=frame");
    expect(url).not.toContain(token);
    expect(url).not.toContain("token=");

    act(() => getSocketAt(0).simulateOpen());

    expect(result.current.connectionState).toBe("connected");
    const firstSent = JSON.parse(getSocketAt(0).sent[0] ?? "{}");
    expect(firstSent).toEqual({ action: "auth", token });
  });

  it("shares a single WebSocket connection across multiple mounted hook instances", () => {
    act(() => useAuthStore.getState().setAccessToken(makeToken()));
    const first = renderHook(() => useRealtimeConnection());
    const second = renderHook(() => useRealtimeConnection());

    expect(FakeWebSocket.instances).toHaveLength(1);
    act(() => getSocketAt(0).simulateOpen());

    expect(first.result.current.connectionState).toBe("connected");
    expect(second.result.current.connectionState).toBe("connected");
  });

  it("delivers a message to a subscribed topic's listener", () => {
    act(() => useAuthStore.getState().setAccessToken(makeToken()));
    const { result } = renderHook(() => useRealtimeConnection());
    act(() => getSocketAt(0).simulateOpen());

    const listener = vi.fn();
    act(() => {
      result.current.subscribe("quote:AAPL", listener);
    });

    act(() => {
      getSocketAt(0).simulateMessage({
        type: "quote",
        topic: "quote:AAPL",
        data: { price: "150" },
      });
    });

    expect(listener).toHaveBeenCalledWith({
      type: "quote",
      topic: "quote:AAPL",
      data: { price: "150" },
    });
  });

  it("does not deliver a message to a listener subscribed to a different topic", () => {
    act(() => useAuthStore.getState().setAccessToken(makeToken()));
    const { result } = renderHook(() => useRealtimeConnection());
    act(() => getSocketAt(0).simulateOpen());

    const listener = vi.fn();
    act(() => {
      result.current.subscribe("quote:AAPL", listener);
    });
    act(() => {
      getSocketAt(0).simulateMessage({ type: "quote", topic: "quote:MSFT" });
    });

    expect(listener).not.toHaveBeenCalled();
  });

  it("sends a subscribe action and unsubscribes only when the last listener is removed", () => {
    act(() => useAuthStore.getState().setAccessToken(makeToken()));
    const { result } = renderHook(() => useRealtimeConnection());
    act(() => getSocketAt(0).simulateOpen());

    let unsubscribeA: () => void;
    let unsubscribeB: () => void;
    act(() => {
      unsubscribeA = result.current.subscribe("ai:AAPL", vi.fn());
      unsubscribeB = result.current.subscribe("ai:AAPL", vi.fn());
    });

    act(() => unsubscribeA());
    let sent = getSocketAt(0).sent.map((s) => JSON.parse(s));
    expect(sent).toContainEqual({ action: "subscribe", topics: ["ai:AAPL"] });
    expect(sent).not.toContainEqual({ action: "unsubscribe", topics: ["ai:AAPL"] });

    act(() => unsubscribeB());
    sent = getSocketAt(0).sent.map((s) => JSON.parse(s));
    expect(sent).toContainEqual({ action: "unsubscribe", topics: ["ai:AAPL"] });
  });

  it("re-subscribes to every previously-subscribed topic after a transient reconnect", () => {
    act(() => useAuthStore.getState().setAccessToken(makeToken()));
    const { result } = renderHook(() => useRealtimeConnection());
    act(() => getSocketAt(0).simulateOpen());

    act(() => {
      result.current.subscribe("quote:AAPL", vi.fn());
    });

    act(() => getSocketAt(0).simulateClose(1006, "network drop"));
    expect(result.current.connectionState).toBe("reconnecting");

    act(() => vi.advanceTimersByTime(1_000));
    expect(FakeWebSocket.instances).toHaveLength(2);
    act(() => getSocketAt(1).simulateOpen());

    const sentOnSecondSocket = getSocketAt(1).sent.map((s) => JSON.parse(s));
    expect(sentOnSecondSocket).toContainEqual({ action: "subscribe", topics: ["quote:AAPL"] });
  });

  it("stops reconnecting with an expired token on close 1008, refreshes once, and reconnects with the fresh token", async () => {
    const oldToken = makeToken(15 * 60, "old-jti");
    const freshToken = makeToken(30 * 60, "fresh-jti");

    const refreshSpy = vi
      .spyOn(authApi, "refreshAccessToken")
      .mockResolvedValue({ access_token: freshToken, token_type: "bearer" });

    act(() => useAuthStore.getState().setAccessToken(oldToken));
    const { result } = renderHook(() => useRealtimeConnection());
    act(() => getSocketAt(0).simulateOpen());

    // Server closes with 1008 because the token expired/was rejected
    await act(async () => {
      getSocketAt(0).simulateClose(1008, "Access token has expired");
      await Promise.resolve();
      await Promise.resolve();
    });

    expect(refreshSpy).toHaveBeenCalledTimes(1);
    expect(useAuthStore.getState().accessToken).toBe(freshToken);
    expect(FakeWebSocket.instances).toHaveLength(2);

    act(() => getSocketAt(1).simulateOpen());
    expect(result.current.connectionState).toBe("connected");
    const authFrame = JSON.parse(getSocketAt(1).sent[0] ?? "{}");
    expect(authFrame).toEqual({ action: "auth", token: freshToken });
  });

  it("clears session and stays offline when 1008 auth refresh fails (no infinite reconnect loop)", async () => {
    const oldToken = makeToken(15 * 60, "revoked-jti");
    const refreshSpy = vi
      .spyOn(authApi, "refreshAccessToken")
      .mockRejectedValue(new Error("Refresh token revoked"));

    act(() => useAuthStore.getState().setAccessToken(oldToken));
    const { result } = renderHook(() => useRealtimeConnection());
    act(() => getSocketAt(0).simulateOpen());

    await act(async () => {
      getSocketAt(0).simulateClose(1008, "Access token has expired");
      await Promise.resolve();
      await Promise.resolve();
    });

    expect(refreshSpy).toHaveBeenCalledTimes(1);
    expect(useAuthStore.getState().isAuthenticated).toBe(false);
    expect(result.current.connectionState).toBe("offline");

    // Advance timers far into the future — no further sockets may open.
    act(() => vi.advanceTimersByTime(120_000));
    expect(FakeWebSocket.instances).toHaveLength(1);
  });

  it("bounds transient reconnect attempts and transitions to offline after MAX_RECONNECT_ATTEMPTS", () => {
    act(() => useAuthStore.getState().setAccessToken(makeToken(60 * 60)));
    const { result } = renderHook(() => useRealtimeConnection());

    // Initial connection + 5 retries = 6 sockets total; 6th close stops retrying.
    for (let i = 0; i < 6; i++) {
      act(() => getSocketAt(i).simulateClose(1006, "offline"));
      act(() => vi.advanceTimersByTime(35_000));
    }

    expect(FakeWebSocket.instances).toHaveLength(6);
    expect(result.current.connectionState).toBe("offline");

    // Advancing further never spawns a 7th socket.
    act(() => vi.advanceTimersByTime(300_000));
    expect(FakeWebSocket.instances).toHaveLength(6);
  });

  it("closes the socket and reports offline when the user logs out", () => {
    act(() => useAuthStore.getState().setAccessToken(makeToken()));
    const { result } = renderHook(() => useRealtimeConnection());
    act(() => getSocketAt(0).simulateOpen());

    act(() => useAuthStore.getState().clearSession());

    expect(result.current.connectionState).toBe("offline");
  });
});
