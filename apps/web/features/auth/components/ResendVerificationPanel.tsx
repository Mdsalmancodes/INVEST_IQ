"use client";

import { CheckCircle2, Clock, Loader2, Mail, RefreshCw } from "lucide-react";
import { useEffect, useState } from "react";

import { ApiError, authApi } from "../../../lib/auth-api";

export const RESEND_COOLDOWN_SECONDS = 60;

export interface ResendVerificationPanelProps {
  initialEmail?: string;
  compact?: boolean;
  heading?: string;
  description?: string;
}

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

/**
 * ResendVerificationPanel — Reusable, enumeration-safe email verification recovery panel.
 * Supports prefilled email, 60-second client/server cooldown countdown, mobile keyboard
 * hygiene, and clear Gmail / Spam / Junk folder guidance.
 */
export function ResendVerificationPanel({
  initialEmail = "",
  compact = false,
  heading = "Resend Verification Email",
  description = "Enter your registered email address to receive a fresh activation link.",
}: ResendVerificationPanelProps) {
  const [email, setEmail] = useState(initialEmail);
  const [isSending, setIsSending] = useState(false);
  const [cooldownSeconds, setCooldownSeconds] = useState(0);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  useEffect(() => {
    if (initialEmail && !email) {
      setEmail(initialEmail);
    }
  }, [initialEmail, email]);

  useEffect(() => {
    if (cooldownSeconds <= 0) return;
    const timer = setInterval(() => {
      setCooldownSeconds((prev) => (prev > 1 ? prev - 1 : 0));
    }, 1000);
    return () => clearInterval(timer);
  }, [cooldownSeconds]);

  const handleResend = async () => {
    setErrorMessage(null);
    setSuccessMessage(null);

    const normalized = email.trim().toLowerCase();
    if (!EMAIL_PATTERN.test(normalized)) {
      setErrorMessage("Please enter a valid email address.");
      return;
    }

    setIsSending(true);
    try {
      const response = await authApi.resendVerificationEmail(normalized);
      setSuccessMessage(
        response?.message ||
          "If an unverified account exists for this email, a fresh verification link has been sent. Please check your Gmail Inbox, Spam, or Junk folder."
      );
      setCooldownSeconds(RESEND_COOLDOWN_SECONDS);
    } catch (error) {
      if (error instanceof ApiError) {
        if (error.status === 429) {
          const wait = error.retryAfterSeconds ?? RESEND_COOLDOWN_SECONDS;
          setCooldownSeconds(wait);
          setErrorMessage(
            error.message ||
              `Please wait ${wait} seconds before requesting another verification email.`
          );
        } else {
          setErrorMessage(error.message);
        }
      } else {
        setErrorMessage("Unable to send verification email right now. Please try again.");
      }
    } finally {
      setIsSending(false);
    }
  };

  return (
    <div
      className={`w-full rounded-xl border border-cyan-500/25 bg-[#04101c]/80 text-left backdrop-blur-md ${
        compact ? "p-3.5" : "p-4"
      }`}
    >
      <div className="flex items-center gap-2 mb-1">
        <Mail className="h-3.5 w-3.5 text-cyan-400 shrink-0" aria-hidden="true" />
        <h3 className="text-xs font-semibold tracking-wide text-white">{heading}</h3>
      </div>
      <p className="text-[11px] text-slate-400 leading-relaxed mb-3">{description}</p>

      <div className="flex flex-col gap-2.5">
        <input
          type="email"
          inputMode="email"
          autoComplete="email"
          autoCapitalize="none"
          autoCorrect="off"
          spellCheck={false}
          aria-label="Verification email address"
          placeholder="you@example.com"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          disabled={isSending}
          className="h-10 w-full rounded-lg border border-slate-700/80 bg-[#02070D]/85 px-3 text-xs text-slate-100 placeholder-slate-500 focus:border-cyan-400 focus:outline-none focus:ring-1 focus:ring-cyan-400/50"
        />

        {successMessage && (
          <div
            role="status"
            className="flex items-start gap-2 rounded-lg border border-emerald-500/30 bg-emerald-950/35 p-2.5 text-[11px] text-emerald-300 leading-relaxed"
          >
            <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400 shrink-0 mt-0.5" />
            <span>{successMessage}</span>
          </div>
        )}

        {errorMessage && (
          <div
            role="alert"
            className="flex items-start gap-2 rounded-lg border border-rose-500/30 bg-rose-950/35 p-2.5 text-[11px] text-rose-300 leading-relaxed"
          >
            <span className="shrink-0 text-rose-400 font-bold">✕</span>
            <span>{errorMessage}</span>
          </div>
        )}

        <button
          type="button"
          onClick={handleResend}
          disabled={isSending || cooldownSeconds > 0}
          className="flex h-9 w-full items-center justify-center gap-1.5 rounded-lg border border-cyan-500/40 bg-cyan-500/15 px-3 text-xs font-semibold text-cyan-200 transition-all hover:bg-cyan-500/25 hover:text-white active:scale-[0.99] disabled:opacity-50 disabled:pointer-events-none"
        >
          {isSending ? (
            <>
              <Loader2 className="h-3.5 w-3.5 animate-spin text-cyan-300" />
              <span>Sending verification email…</span>
            </>
          ) : cooldownSeconds > 0 ? (
            <>
              <Clock className="h-3.5 w-3.5 text-cyan-300" />
              <span>Resend available in {cooldownSeconds}s</span>
            </>
          ) : (
            <>
              <RefreshCw className="h-3.5 w-3.5 text-cyan-300" />
              <span>Resend Verification Email</span>
            </>
          )}
        </button>

        <p className="text-[10px] text-slate-400 leading-relaxed text-center">
          Please check your <span className="text-slate-200">Gmail Inbox, Spam, and Junk</span>{" "}
          folders. New links replace any previous verification email.
        </p>
      </div>
    </div>
  );
}

