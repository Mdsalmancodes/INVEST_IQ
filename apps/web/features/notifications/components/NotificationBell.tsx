"use client";

import { alertNotificationTickSchema } from "@investiq/validation";
import { useQueryClient } from "@tanstack/react-query";
import { Bell, Check, CheckCheck, ExternalLink } from "lucide-react";
import Link from "next/link";
import { AnimatePresence, motion } from "motion/react";
import { useEffect, useRef, useState } from "react";

import { showToast } from "../../realtime/components/Toast";
import { useRealtimeConnection } from "../../realtime/hooks/useRealtimeConnection";
import {
  notificationKeys,
  useMarkAllNotificationsAsRead,
  useMarkNotificationAsRead,
  useNotifications,
} from "../hooks/useNotifications";

export function NotificationBell() {
  const [isOpen, setIsOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);
  const queryClient = useQueryClient();
  const { data, isLoading } = useNotifications({ pageSize: 10 });
  const markAsRead = useMarkNotificationAsRead();
  const markAllAsRead = useMarkAllNotificationsAsRead();
  const { subscribe } = useRealtimeConnection();

  const unreadCount = data?.unread_count ?? 0;
  const notifications = data?.items ?? [];

  // Listen for realtime push alerts over WebSocket
  useEffect(() => {
    return subscribe("alert", (envelope) => {
      const parsed = alertNotificationTickSchema.safeParse(envelope.data);
      if (!parsed.success) return;
      const notification = parsed.data;

      showToast({
        title: notification.title,
        description: notification.body,
        variant: "warning",
      });
      queryClient.invalidateQueries({ queryKey: notificationKeys.all });
    });
  }, [subscribe, queryClient]);

  // Close dropdown on outside click or escape key
  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    }
    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setIsOpen(false);
      }
    }
    if (isOpen) {
      document.addEventListener("mousedown", handleClickOutside);
      document.addEventListener("keydown", handleKeyDown);
    }
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [isOpen]);

  return (
    <div className="relative" ref={dropdownRef}>
      <button
        type="button"
        id="notification-bell-btn"
        onClick={() => setIsOpen((prev) => !prev)}
        aria-label={`Notifications (${unreadCount} unread)`}
        aria-expanded={isOpen}
        className="relative flex h-9 w-9 items-center justify-center rounded-lg border border-slate-200 dark:border-cyan-500/20 bg-white/90 dark:bg-[#061521]/80 text-cyan-700 dark:text-cyan-300 shadow-sm dark:shadow-[0_0_12px_rgba(0,240,255,0.15)] transition-all hover:border-cyan-500/40 hover:bg-cyan-50 dark:hover:border-cyan-400 dark:hover:bg-cyan-500/15 hover:shadow-md dark:hover:shadow-[0_0_18px_rgba(0,240,255,0.35)]"
      >
        <Bell className="h-4 w-4" />
        {unreadCount > 0 && (
          <span className="absolute -top-1 -right-1 flex h-4 min-w-4 items-center justify-center rounded-full bg-cyan-500 dark:bg-cyan-400 px-1 text-[10px] font-bold text-white dark:text-black shadow-sm dark:shadow-[0_0_8px_rgba(0,240,255,0.8)]">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-cyan-400 opacity-60" />
            <span className="relative">{unreadCount > 99 ? "99+" : unreadCount}</span>
          </span>
        )}
      </button>

      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, y: 8, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 8, scale: 0.95 }}
            transition={{ duration: 0.15 }}
            id="notification-dropdown"
            className="absolute right-0 mt-2 w-80 sm:w-96 rounded-xl border border-slate-200 dark:border-cyan-500/30 bg-white/95 dark:bg-[#02070D]/95 backdrop-blur-2xl shadow-xl dark:shadow-[0_8px_32px_rgba(0,0,0,0.8)] z-50 overflow-hidden"
          >
            {/* Header */}
            <div className="flex items-center justify-between border-b border-slate-200 dark:border-cyan-500/20 px-4 py-3 bg-slate-50 dark:bg-cyan-950/20">
              <div className="flex items-center gap-2">
                <span className="text-sm font-semibold tracking-wide text-text-primary">
                  Notifications
                </span>
                {unreadCount > 0 && (
                  <span className="rounded-full bg-cyan-500/10 dark:bg-cyan-500/20 border border-cyan-500/30 dark:border-cyan-500/40 px-2 py-0.5 text-[11px] font-mono font-medium text-cyan-700 dark:text-cyan-300">
                    {unreadCount} new
                  </span>
                )}
              </div>
              {unreadCount > 0 && (
                <button
                  type="button"
                  id="mark-all-read-btn"
                  onClick={() => markAllAsRead.mutate()}
                  disabled={markAllAsRead.isPending}
                  className="flex items-center gap-1 text-xs text-cyan-600 dark:text-cyan-400 hover:text-cyan-700 dark:hover:text-cyan-300 hover:underline transition-colors disabled:opacity-50"
                >
                  <CheckCheck className="h-3.5 w-3.5" />
                  <span>Mark all read</span>
                </button>
              )}
            </div>

            {/* List */}
            <div className="max-h-80 overflow-y-auto divide-y divide-slate-100 dark:divide-cyan-500/10">
              {isLoading ? (
                <div className="p-6 text-center text-xs text-text-secondary/70">
                  <div className="h-4 w-4 animate-spin rounded-full border border-cyan-400 border-t-transparent mx-auto mb-2" />
                  Loading notifications...
                </div>
              ) : notifications.length === 0 ? (
                <div className="p-8 text-center text-xs text-text-secondary">
                  <Bell className="h-8 w-8 text-cyan-500/30 mx-auto mb-2" />
                  No notifications yet.
                </div>
              ) : (
                notifications.map((notification) => (
                  <div
                    key={notification.id}
                    className={`flex items-start justify-between gap-3 p-3.5 transition-colors ${
                      notification.is_read
                        ? "bg-transparent opacity-65 hover:opacity-90"
                        : "bg-cyan-500/5 hover:bg-cyan-500/10 border-l-2 border-cyan-500 dark:border-cyan-400"
                    }`}
                  >
                    <div className="min-w-0 flex-1">
                      <p className="text-xs font-semibold text-text-primary truncate">
                        {notification.title}
                      </p>
                      <p className="mt-0.5 text-[11px] text-text-secondary leading-relaxed line-clamp-2">
                        {notification.body}
                      </p>
                      <span className="mt-1 block text-[10px] font-mono text-text-secondary/50">
                        {new Date(notification.created_at).toLocaleTimeString([], {
                          hour: "2-digit",
                          minute: "2-digit",
                        })}
                      </span>
                    </div>

                    {!notification.is_read && (
                      <button
                        type="button"
                        onClick={() => markAsRead.mutate(notification.id)}
                        disabled={markAsRead.isPending}
                        title="Mark as read"
                        className="flex h-6 w-6 shrink-0 items-center justify-center rounded-md border border-cyan-500/30 bg-cyan-50 dark:bg-cyan-950/40 text-cyan-700 dark:text-cyan-300 hover:bg-cyan-100 dark:hover:bg-cyan-500/30 transition-colors"
                      >
                        <Check className="h-3 w-3" />
                      </button>
                    )}
                  </div>
                ))
              )}
            </div>

            {/* Footer */}
            <div className="border-t border-slate-200 dark:border-cyan-500/20 bg-slate-50 dark:bg-cyan-950/10 p-2.5 text-center">
              <Link
                href="/dashboard/notifications"
                onClick={() => setIsOpen(false)}
                className="inline-flex items-center gap-1.5 text-xs font-medium text-cyan-600 dark:text-cyan-400 hover:text-cyan-700 dark:hover:text-cyan-300 transition-colors"
              >
                <span>View all notifications</span>
                <ExternalLink className="h-3 w-3" />
              </Link>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
