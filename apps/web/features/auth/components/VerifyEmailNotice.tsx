"use client";

import { CheckCircle2, Clock, Loader2, Mail, RefreshCw } from "lucide-react";
import { motion } from "motion/react";
import Link from "next/link";
import { useEffect, useState } from "react";

import { ApiError, authApi } from "../../../lib/auth-api";
import { RESEND_COOLDOWN_SECONDS } from "./ResendVerificationPanel";

export interface VerifyEmailNoticeProps {
  email: string;
}

/**
 * VerifyEmailNotice — Shown after registration with 60-second resend cooldown,
 * Gmail / Spam / Junk folder guidance, and enumeration-safe confirmation.
 */
export function VerifyEmailNotice({ email }: VerifyEmailNoticeProps) {
  const [status, setStatus] = useState<"idle" | "sending" | "sent" | "error">("idle");
  const [feedbackMessage, setFeedbackMessage] = useState<string | null>(null);
  const [cooldownSeconds, setCooldownSeconds] = useState<number>(0);

  useEffect(() => {
    if (cooldownSeconds <= 0) return;
    const timer = setInterval(() => {
      setCooldownSeconds((prev) => (prev > 1 ? prev - 1 : 0));
    }, 1000);
    return () => clearInterval(timer);
  }, [cooldownSeconds]);

  const handleResend = async () => {
    setStatus("sending");
    setFeedbackMessage(null);
    try {
      const response = await authApi.resendVerificationEmail(email.trim().toLowerCase());
      setStatus("sent");
      setFeedbackMessage(
        response?.message ||
          "A fresh verification link has been sent. Please check your Gmail Inbox, Spam, or Junk folder."
      );
      setCooldownSeconds(RESEND_COOLDOWN_SECONDS);
    } catch (error) {
      setStatus("error");
      if (error instanceof ApiError && error.status === 429) {
        const wait = error.retryAfterSeconds ?? RESEND_COOLDOWN_SECONDS;
        setCooldownSeconds(wait);
        setFeedbackMessage(
          error.message ||
            `Please wait ${wait} seconds before requesting another verification email.`
        );
      } else if (error instanceof ApiError) {
        setFeedbackMessage(error.message);
      } else {
        setFeedbackMessage("Couldn't resend the email right now. Please try again.");
      }
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.96 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.3 }}
      className="flex w-full flex-col items-center gap-5 text-center"
    >
      <div className="relative flex h-16 w-16 items-center justify-center rounded-2xl border border-cyan-400/40 bg-cyan-950/40 shadow-[0_0_30px_rgba(0,240,255,0.3)]">
        <Mail className="h-8 w-8 text-cyan-400" />
      </div>

      <div className="flex flex-col gap-1.5">
        <h2 className="text-xl font-bold tracking-tight text-white">Check Your Inbox</h2>
        <p className="text-xs text-slate-300 max-w-xs leading-relaxed">
          We&apos;ve dispatched a secure activation link to{" "}
          <strong className="text-cyan-300 font-semibold">{email}</strong>. Click the link to
          verify your identity.
        </p>
        <p className="text-[11px] text-slate-400 max-w-xs leading-relaxed">
          If you don&apos;t see it right away, please check your{" "}
          <span className="text-slate-200 font-medium">Gmail Inbox, Spam, or Junk</span> folder.
        </p>
      </div>

      {status === "sent" && feedbackMessage && (
        <div
          role="status"
          className="flex items-start gap-2 rounded-xl border border-emerald-500/30 bg-emerald-950/30 px-3.5 py-2.5 text-left text-xs text-emerald-300 backdrop-blur-md"
        >
          <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0 mt-0.5" />
          <span>{feedbackMessage}</span>
        </div>
      )}

      {status === "error" && feedbackMessage && (
        <div
          role="alert"
          className="flex items-start gap-2 rounded-xl border border-rose-500/30 bg-rose-950/30 px-3.5 py-2.5 text-left text-xs text-rose-300 backdrop-blur-md"
        >
          <span className="text-rose-400 font-bold shrink-0">✕</span>
          <span>{feedbackMessage}</span>
        </div>
      )}

      <button
        type="button"
        onClick={handleResend}
        disabled={status === "sending" || cooldownSeconds > 0}
        className="group relative flex h-10 items-center justify-center gap-2 rounded-xl border border-slate-700/80 bg-[#081a28]/70 px-5 text-xs font-semibold text-slate-200 backdrop-blur-md transition-all duration-200 hover:border-cyan-400/50 hover:bg-[#0c263c] hover:text-white hover:shadow-[0_0_20px_rgba(0,240,255,0.2)] active:scale-[0.98] disabled:opacity-50 disabled:pointer-events-none"
      >
        {status === "sending" ? (
          <>
            <Loader2 className="h-4 w-4 animate-spin text-cyan-400" />
            <span>RESENDING…</span>
          </>
        ) : cooldownSeconds > 0 ? (
          <>
            <Clock className="h-4 w-4 text-cyan-400" />
            <span>Resend available in {cooldownSeconds}s</span>
          </>
        ) : (
          <>
            <RefreshCw className="h-3.5 w-3.5 text-cyan-400" />
            <span>Resend Verification Email</span>
          </>
        )}
      </button>

      <Link
        href="/login"
        className="text-xs font-semibold text-cyan-400 hover:text-cyan-300 transition-colors hover:underline"
      >
        Proceed to Sign In
      </Link>
    </motion.div>
  );
}
