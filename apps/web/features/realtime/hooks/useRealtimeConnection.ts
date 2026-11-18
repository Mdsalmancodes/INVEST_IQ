"use client";

import { useCallback, useEffect, useState } from "react";

import { getClientApiBaseUrl } from "../../../lib/api-client-helpers";
import { authApi } from "../../../lib/auth-api";
import { useAuthStore } from "../../../store/auth-store";

/**
 * Builds the WebSocket URL for first-frame authentication.
 * Never appends the JWT to the URL query string so tokens cannot leak into
 * browser history, reverse-proxy (Nginx) logs, or Uvicorn access logs.
 */
function toWebSocketUrl(): string {
  const httpBaseUrl = getClientApiBaseUrl();
  if (!httpBaseUrl && typeof window !== "undefined") {
    const wsProto = window.location.protocol === "https:" ? "wss:" : "ws:";
    return `${wsProto}//${window.location.host}/api/v1/realtime/ws?auth=frame`;
  }
  const wsBase = (httpBaseUrl || "http://localhost:8000").replace(/^http/, "ws");
  return `${wsBase}/api/v1/realtime/ws?auth=frame`;
}

export type RealtimeConnectionState = "connecting" | "connected" | "reconnecting" | "offline";

export interface RealtimeEnvelope {
  type: string;
  topic?: string;
  data?: unknown;
  [key: string]: unknown;
}

type MessageListener = (envelope: RealtimeEnvelope) => void;
type StateListener = (state: RealtimeConnectionState) => void;

const INITIAL_BACKOFF_MS = 1_000;
const MAX_BACKOFF_MS = 30_000;
const MAX_RECONNECT_ATTEMPTS = 5;
const CLIENT_PING_INTERVAL_MS = 20_000;
const WS_POLICY_VIOLATION_CLOSE_CODE = 1008;
const TOKEN_EXPIRY_SAFETY_MARGIN_MS = 5_000;

export interface UseRealtimeConnectionResult {
  connectionState: RealtimeConnectionState;
  subscribe: (topic: string, listener: MessageListener) => () => void;
}

/**
 * True module-level singleton managing ONE WebSocket connection per browser tab.
 *
 * All components calling `useRealtimeConnection()` (ConnectionStatusBadge,
 * DashboardLayout, and live widgets) share this single underlying socket and
 * topic ref-count table instead of opening duplicate simultaneous sockets.
 */
class RealtimeConnectionManager {
  private socket: WebSocket | null = null;
  private connectionState: RealtimeConnectionState = "offline";
  private stateListeners = new Set<StateListener>();
  private listenersByTopic = new Map<string, Set<MessageListener>>();
  private activeSubscribers = 0;

  private reconnectTimer: ReturnType<typeof setTimeout> | null = null;
  private pingTimer: ReturnType<typeof setInterval> | null = null;
  private backoffMs = INITIAL_BACKOFF_MS;
  private reconnectAttempts = 0;
  private hasConnectedOnce = false;
  private activeToken: string | null = null;
  private authRefreshAttemptedForToken: string | null = null;
  private isRefreshingAuth = false;
  private intentionalCloseSockets = new WeakSet<WebSocket>();
  private unsubscribeAuthStore: (() => void) | null = null;
  private onlineListenerAttached = false;

  private handleOnline = (): void => {
    const { isAuthenticated, accessToken } = useAuthStore.getState();
    if (
      this.activeSubscribers > 0 &&
      isAuthenticated &&
      accessToken &&
      this.connectionState === "offline"
    ) {
      this.reconnectAttempts = 0;
      this.backoffMs = INITIAL_BACKOFF_MS;
      this.authRefreshAttemptedForToken = null;
      void this.connect();
    }
  };

  getState(): RealtimeConnectionState {
    return this.connectionState;
  }

  private setState(next: RealtimeConnectionState): void {
    if (this.connectionState === next) return;
    this.connectionState = next;
    for (const listener of this.stateListeners) {
      listener(next);
    }
  }

  private clearTimers(): void {
    if (this.reconnectTimer !== null) {
      clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }
    if (this.pingTimer !== null) {
      clearInterval(this.pingTimer);
      this.pingTimer = null;
    }
  }

  private closeCurrentSocket(): void {
    const existing = this.socket;
    this.socket = null;
    if (existing) {
      this.intentionalCloseSockets.add(existing);
      try {
        existing.close();
      } catch {
        // Ignore already-closed socket errors.
      }
    }
  }

  private sendAction(action: string, extra?: Record<string, unknown>): void {
    const socket = this.socket;
    if (socket && socket.readyState === WebSocket.OPEN) {
      socket.send(JSON.stringify({ action, ...extra }));
    }
  }

  private ensureStoreSubscribed(): void {
    if (!this.unsubscribeAuthStore) {
      this.unsubscribeAuthStore = useAuthStore.subscribe((state, prevState) => {
        if (this.activeSubscribers <= 0) return;

        if (!state.isAuthenticated || !state.accessToken) {
          this.disconnect();
          return;
        }

        if (
          state.accessToken !== prevState.accessToken ||
          (!prevState.isAuthenticated && state.isAuthenticated)
        ) {
          this.reconnectAttempts = 0;
          this.backoffMs = INITIAL_BACKOFF_MS;
          this.authRefreshAttemptedForToken = null;
          this.clearTimers();
          this.closeCurrentSocket();
          void this.connect();
        }
      });
    }

    if (!this.onlineListenerAttached && typeof window !== "undefined") {
      window.addEventListener("online", this.handleOnline);
      this.onlineListenerAttached = true;
    }
  }

  attach(listener: StateListener): () => void {
    this.stateListeners.add(listener);
    this.activeSubscribers += 1;
    this.ensureStoreSubscribed();

    const { isAuthenticated, accessToken } = useAuthStore.getState();
    if (isAuthenticated && accessToken) {
      if (!this.socket && this.reconnectTimer === null && !this.isRefreshingAuth) {
        this.reconnectAttempts = 0;
        this.backoffMs = INITIAL_BACKOFF_MS;
        this.hasConnectedOnce = false;
        void this.connect();
      }
    } else {
      this.setState("offline");
    }

    listener(this.connectionState);

    return () => {
      this.stateListeners.delete(listener);
      this.activeSubscribers = Math.max(0, this.activeSubscribers - 1);
      if (this.activeSubscribers === 0) {
        this.disconnect();
      }
    };
  }

  subscribeTopic(topic: string, listener: MessageListener): () => void {
    const wasAlreadySubscribed = this.listenersByTopic.has(topic);
    let listeners = this.listenersByTopic.get(topic);
    if (!listeners) {
      listeners = new Set();
      this.listenersByTopic.set(topic, listeners);
    }
    listeners.add(listener);

    if (!wasAlreadySubscribed) {
      this.sendAction("subscribe", { topics: [topic] });
    }

    return () => {
      const currentListeners = this.listenersByTopic.get(topic);
      if (!currentListeners) return;
      currentListeners.delete(listener);
      if (currentListeners.size === 0) {
        this.listenersByTopic.delete(topic);
        this.sendAction("unsubscribe", { topics: [topic] });
      }
    };
  }

  private async attemptAuthRecovery(rejectedToken: string): Promise<void> {
    if (this.isRefreshingAuth) return;

    // Never retry auth refresh endlessly for the same rejected token.
    if (this.authRefreshAttemptedForToken === rejectedToken) {
      this.clearTimers();
      this.closeCurrentSocket();
      useAuthStore.getState().clearSession();
      this.setState("offline");
      return;
    }

    this.authRefreshAttemptedForToken = rejectedToken;
    this.isRefreshingAuth = true;
    this.setState("reconnecting");

    try {
      const result = await authApi.refreshAccessToken();
      if (!result?.access_token || result.access_token === rejectedToken) {
        useAuthStore.getState().clearSession();
        this.setState("offline");
        return;
      }

      // Updating the store triggers our store subscriber (or we connect below
      // if no subscriber fired because activeSubscribers changed).
      this.isRefreshingAuth = false;
      useAuthStore.getState().setAccessToken(result.access_token);
      if (
        this.activeSubscribers > 0 &&
        !this.socket &&
        this.reconnectTimer === null &&
        useAuthStore.getState().isAuthenticated
      ) {
        void this.connect();
      }
    } catch {
      this.isRefreshingAuth = false;
      this.clearTimers();
      this.closeCurrentSocket();
      useAuthStore.getState().clearSession();
      this.setState("offline");
    } finally {
      this.isRefreshingAuth = false;
    }
  }

  private async connect(): Promise<void> {
    if (this.activeSubscribers <= 0) return;

    const { isAuthenticated, accessToken, expiresAt } = useAuthStore.getState();
    if (!isAuthenticated || !accessToken) {
      this.setState("offline");
      return;
    }

    // If the in-memory token is already locally expired, refresh BEFORE opening
    // a doomed WebSocket handshake.
    if (
      expiresAt !== null &&
      Date.now() >= expiresAt - TOKEN_EXPIRY_SAFETY_MARGIN_MS
    ) {
      await this.attemptAuthRecovery(accessToken);
      return;
    }

    this.clearTimers();
    this.closeCurrentSocket();

    this.activeToken = accessToken;
    this.setState(this.hasConnectedOnce ? "reconnecting" : "connecting");

    const socket = new WebSocket(toWebSocketUrl());
    this.socket = socket;

    socket.onopen = () => {
      if (this.socket !== socket) return;

      // First frame MUST be auth so the JWT never travels in the URL.
      socket.send(JSON.stringify({ action: "auth", token: accessToken }));

      this.backoffMs = INITIAL_BACKOFF_MS;
      this.reconnectAttempts = 0;
      this.hasConnectedOnce = true;
      this.setState("connected");

      const topics = Array.from(this.listenersByTopic.keys());
      if (topics.length > 0) {
        this.sendAction("subscribe", { topics });
      }

      if (this.pingTimer !== null) clearInterval(this.pingTimer);
      this.pingTimer = setInterval(() => this.sendAction("ping"), CLIENT_PING_INTERVAL_MS);
    };

    socket.onmessage = (event) => {
      if (this.socket !== socket) return;
      let envelope: RealtimeEnvelope;
      try {
        envelope = JSON.parse(event.data as string) as RealtimeEnvelope;
      } catch {
        return;
      }
      if (envelope.topic) {
        const listeners = this.listenersByTopic.get(envelope.topic);
        if (listeners) {
          for (const listener of listeners) listener(envelope);
        }
      }
    };

    socket.onclose = (event?: { code?: number; reason?: string }) => {
      if (this.pingTimer !== null) {
        clearInterval(this.pingTimer);
        this.pingTimer = null;
      }

      const wasIntentional = this.intentionalCloseSockets.has(socket);
      if (this.socket === socket) {
        this.socket = null;
      }
      if (wasIntentional || this.activeSubscribers <= 0) {
        return;
      }

      const currentAuth = useAuthStore.getState();
      if (!currentAuth.isAuthenticated || !currentAuth.accessToken) {
        this.setState("offline");
        return;
      }

      const closeCode = event?.code;
      const closeReason = (event?.reason ?? "").toLowerCase();
      const isAuthFailure =
        closeCode === WS_POLICY_VIOLATION_CLOSE_CODE ||
        closeReason.includes("expired") ||
        closeReason.includes("revoked") ||
        closeReason.includes("invalid access token");

      if (isAuthFailure) {
        // If a newer token is already in the store (e.g. rotated by useSessionManager),
        // immediately reconnect with the fresh token; otherwise run single-flight refresh.
        if (currentAuth.accessToken !== this.activeToken) {
          this.reconnectAttempts = 0;
          this.backoffMs = INITIAL_BACKOFF_MS;
          void this.connect();
          return;
        }
        void this.attemptAuthRecovery(this.activeToken ?? currentAuth.accessToken);
        return;
      }

      // Bounded exponential backoff for transient network drops.
      if (this.reconnectAttempts >= MAX_RECONNECT_ATTEMPTS) {
        this.setState("offline");
        return;
      }

      this.reconnectAttempts += 1;
      this.setState(this.hasConnectedOnce ? "reconnecting" : "connecting");

      const delay = this.backoffMs;
      this.backoffMs = Math.min(delay * 2, MAX_BACKOFF_MS);
      this.reconnectTimer = setTimeout(() => {
        this.reconnectTimer = null;
        void this.connect();
      }, delay);
    };

    socket.onerror = () => {};
  }

  disconnect(): void {
    this.clearTimers();
    this.closeCurrentSocket();
    this.hasConnectedOnce = false;
    this.reconnectAttempts = 0;
    this.backoffMs = INITIAL_BACKOFF_MS;
    this.activeToken = null;
    this.authRefreshAttemptedForToken = null;
    this.isRefreshingAuth = false;
    this.setState("offline");
  }

  resetForTests(): void {
    this.disconnect();
    this.stateListeners.clear();
    this.listenersByTopic.clear();
    this.activeSubscribers = 0;
    if (this.unsubscribeAuthStore) {
      this.unsubscribeAuthStore();
      this.unsubscribeAuthStore = null;
    }
    if (this.onlineListenerAttached && typeof window !== "undefined") {
      window.removeEventListener("online", this.handleOnline);
      this.onlineListenerAttached = false;
    }
  }
}

const realtimeManager = new RealtimeConnectionManager();

export function __resetRealtimeSingletonForTests(): void {
  realtimeManager.resetForTests();
}

export function useRealtimeConnection(): UseRealtimeConnectionResult {
  const [connectionState, setConnectionState] = useState<RealtimeConnectionState>(() =>
    useAuthStore.getState().isAuthenticated ? realtimeManager.getState() : "offline"
  );

  useEffect(() => {
    return realtimeManager.attach(setConnectionState);
  }, []);

  const subscribe = useCallback((topic: string, listener: MessageListener): (() => void) => {
    return realtimeManager.subscribeTopic(topic, listener);
  }, []);

  return { connectionState, subscribe };
}
