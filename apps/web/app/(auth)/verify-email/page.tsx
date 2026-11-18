"use client";

import { CheckCircle2, Loader2, XCircle } from "lucide-react";
import { motion } from "motion/react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";

import { ResendVerificationPanel } from "../../../features/auth/components/ResendVerificationPanel";
import { ApiError, authApi } from "../../../lib/auth-api";

type VerificationStatus = "verifying" | "success" | "error";

function VerifyEmailPageContent() {
  const searchParams = useSearchParams();
  const token = searchParams.get("token");
  const [status, setStatus] = useState<VerificationStatus>("verifying");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  useEffect(() => {
    if (!token) {
      setStatus("error");
      setErrorMessage("This verification link is missing or invalid.");
      return;
    }

    let isMounted = true;
    authApi
      .verifyEmail(token)
      .then(() => {
        if (isMounted) setStatus("success");
      })
      .catch((error: unknown) => {
        if (!isMounted) return;
        setStatus("error");
        setErrorMessage(
          error instanceof ApiError
            ? error.message
            : "Something went wrong while verifying your email."
        );
      });

    return () => {
      isMounted = false;
    };
  }, [token]);

  if (status === "verifying") {
    return (
      <div className="flex flex-col items-center gap-4 py-4 text-center">
        <Loader2 className="h-8 w-8 animate-spin text-cyan-400" />
        <p role="status" className="text-xs text-slate-300">
          Verifying your email credentials…
        </p>
      </div>
    );
  }

  if (status === "success") {
    return (
      <motion.div
        initial={{ opacity: 0, scale: 0.96 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.3 }}
        className="flex flex-col items-center gap-5 text-center"
      >
        <div className="flex h-14 w-14 items-center justify-center rounded-2xl border border-emerald-400/40 bg-emerald-950/40 shadow-[0_0_25px_rgba(16,185,129,0.25)]">
          <CheckCircle2 className="h-7 w-7 text-emerald-400" />
        </div>
        <div className="flex flex-col gap-1">
          <h2 className="text-xl font-bold tracking-tight text-white">Email Verified</h2>
          <p role="status" className="text-xs text-slate-300">
            Your account has been activated. You may now access the INVEST IQ terminal.
          </p>
        </div>
        <Link
          href="/login"
          className="group flex h-10 w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-cyan-400 to-teal-400 text-xs font-bold text-slate-950 shadow-[0_0_20px_rgba(0,240,255,0.3)] transition-all hover:shadow-[0_0_28px_rgba(0,240,255,0.5)] active:scale-[0.98]"
        >
          Proceed to Sign In →
        </Link>
      </motion.div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.96 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.3 }}
      className="flex flex-col items-center gap-5 text-center"
    >
      <div className="flex h-14 w-14 items-center justify-center rounded-2xl border border-rose-400/40 bg-rose-950/40 shadow-[0_0_25px_rgba(244,63,94,0.25)]">
        <XCircle className="h-7 w-7 text-rose-400" />
      </div>
      <div className="flex flex-col gap-1">
        <h2 className="text-xl font-bold tracking-tight text-white">Verification Failed</h2>
        <p role="alert" className="text-xs text-rose-300">
          {errorMessage}
        </p>
      </div>
      <ResendVerificationPanel
        compact
        heading="Request a Fresh Verification Link"
        description="If your previous link expired, was already used, or pointed to an older address, enter your email below to receive a new link."
      />
      <Link
        href="/login"
        className="text-xs font-semibold text-cyan-400 hover:text-cyan-300 hover:underline"
      >
        Return to Sign In
      </Link>
    </motion.div>
  );
}

export default function VerifyEmailPage() {
  return (
    <Suspense>
      <VerifyEmailPageContent />
    </Suspense>
  );
}
