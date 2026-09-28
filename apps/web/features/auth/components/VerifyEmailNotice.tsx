"use client";

import { CheckCircle2, Loader2, Mail } from "lucide-react";
import { motion } from "motion/react";
import { useState } from "react";

import { authApi } from "../../../lib/auth-api";

export interface VerifyEmailNoticeProps {
  email: string;
}

/**
 * VerifyEmailNotice — Shown after registration with an active link verification state.
 */
export function VerifyEmailNotice({ email }: VerifyEmailNoticeProps) {
  const [status, setStatus] = useState<"idle" | "sending" | "sent" | "error">("idle");

  const handleResend = async () => {
    setStatus("sending");
    try {
      await authApi.requestEmailVerification(email);
      setStatus("sent");
    } catch {
      setStatus("error");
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
      </div>

      {status === "sent" && (
        <div
          role="status"
          className="flex items-center gap-2 rounded-xl border border-emerald-500/30 bg-emerald-950/30 px-3.5 py-2 text-xs text-emerald-300 backdrop-blur-md"
        >
          <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0" />
          <span>Verification email dispatched again.</span>
        </div>
      )}

      {status === "error" && (
        <div
          role="alert"
          className="flex items-center gap-2 rounded-xl border border-rose-500/30 bg-rose-950/30 px-3.5 py-2 text-xs text-rose-300 backdrop-blur-md"
        >
          <span className="text-rose-400 font-bold shrink-0">✕</span>
          <span>Couldn&apos;t resend the email. Please try again.</span>
        </div>
      )}

      <button
        type="button"
        onClick={handleResend}
        disabled={status === "sending"}
        className="group relative flex h-10 items-center justify-center gap-2 rounded-xl border border-slate-700/80 bg-[#081a28]/70 px-5 text-xs font-semibold text-slate-200 backdrop-blur-md transition-all duration-200 hover:border-cyan-400/50 hover:bg-[#0c263c] hover:text-white hover:shadow-[0_0_20px_rgba(0,240,255,0.2)] active:scale-[0.98] disabled:opacity-50"
      >
        {status === "sending" ? (
          <>
            <Loader2 className="h-4 w-4 animate-spin text-cyan-400" />
            <span>RESENDING…</span>
          </>
        ) : (
          <span>Resend Email</span>
        )}
      </button>
    </motion.div>
  );
}
