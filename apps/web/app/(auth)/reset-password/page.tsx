"use client";

import { motion } from "motion/react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useState } from "react";

import { ResetPasswordForm } from "../../../features/auth/components/ResetPasswordForm";

function ResetPasswordPageContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const token = searchParams.get("token");
  const [isDone, setIsDone] = useState(false);

  if (!token) {
    return (
      <div className="flex flex-col items-center gap-4 text-center">
        <div className="rounded-xl border border-rose-500/30 bg-rose-950/30 p-4 text-xs text-rose-300 backdrop-blur-md">
          <p role="alert" className="font-medium">
            This password reset link is missing or invalid. Please request a new one.
          </p>
        </div>
        <Link
          href="/forgot-password"
          className="text-xs font-semibold text-cyan-400 hover:text-cyan-300 hover:underline"
        >
          Request a new link
        </Link>
      </div>
    );
  }

  if (isDone) {
    return (
      <div className="flex flex-col items-center gap-4 text-center">
        <div className="rounded-xl border border-emerald-500/30 bg-emerald-950/30 p-4 text-xs text-emerald-300 backdrop-blur-md">
          <p role="status" className="font-medium">
            Your password has been successfully reset. Redirecting to sign in…
          </p>
        </div>
        <Link
          href="/login"
          className="text-xs font-semibold text-cyan-400 hover:text-cyan-300 hover:underline"
        >
          Go to sign in now
        </Link>
      </div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0, x: -8 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.25, ease: "easeOut" }}
      className="flex w-full flex-col items-center gap-5"
    >
      <div className="flex flex-col items-center gap-1.5 text-center">
        <h1 className="text-2xl font-bold tracking-tight text-white">
          Set A New Password
        </h1>
        <p className="text-xs text-slate-400 max-w-xs">
          Enter and verify your new credential below to regain terminal access.
        </p>
      </div>

      <ResetPasswordForm
        token={token}
        onSuccess={() => {
          setIsDone(true);
          setTimeout(() => router.push("/login"), 2500);
        }}
      />
    </motion.div>
  );
}

export default function ResetPasswordPage() {
  return (
    <Suspense
      fallback={
        <div className="flex w-full items-center justify-center p-8 text-xs font-mono text-cyan-400">
          Verifying security token...
        </div>
      }
    >
      <ResetPasswordPageContent />
    </Suspense>
  );
}
