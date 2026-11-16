"use client";

import { QueryClientProvider } from "@tanstack/react-query";
import { useState } from "react";

import { useSessionManager } from "../features/auth/hooks/useSessionManager";
import { useSilentSessionBootstrap } from "../features/auth/hooks/useSilentSessionBootstrap";
import { ConnectionStatusBadge } from "../features/realtime/components/ConnectionStatusBadge";
import { ToastContainer } from "../features/realtime/components/Toast";
import { ThemeProvider } from "../features/theme";
import { createQueryClient } from "../lib/query-client";

/**
 * Phase 8 addition: useSessionManager runs here so proactive token
 * refresh and idle-timeout auto-logout are active across the entire
 * app, without requiring every page to individually mount it. The hook
 * itself is a no-op whenever there's no active session (isAuthenticated
 * is false), so this has zero effect on public/unauthenticated pages.
 *
 * Post-launch addition: useSilentSessionBootstrap runs BEFORE
 * useSessionManager's own effects can matter — it's what actually
 * populates useAuthStore from the httpOnly refresh-token cookie on a
 * fresh page load/reload.
 *
 * Phase 9 addition: ConnectionStatusBadge and ToastContainer are mounted
 * here for the same reason.
 *
 * Theme addition: ThemeProvider wraps all components with instant
 * variable-swapped Light/Dark mode state and persistence.
 */
export function Providers({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(createQueryClient);
  useSilentSessionBootstrap();
  useSessionManager();
  return (
    <ThemeProvider>
      <QueryClientProvider client={queryClient}>
        <ConnectionStatusBadge />
        <ToastContainer />
        {children}
      </QueryClientProvider>
    </ThemeProvider>
  );
}
