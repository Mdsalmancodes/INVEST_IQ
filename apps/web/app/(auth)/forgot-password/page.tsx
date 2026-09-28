"use client";

import { motion } from "motion/react";
import Link from "next/link";

import { ForgotPasswordForm } from "../../../features/auth/components/ForgotPasswordForm";

export default function ForgotPasswordPage() {
  return (
    <motion.div
      initial={{ opacity: 0, x: -8 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.25, ease: "easeOut" }}
      className="flex w-full flex-col items-center gap-5"
    >
      <div className="flex flex-col items-center gap-1.5 text-center">
        <h1 className="text-2xl font-bold tracking-tight text-white">
          Reset Your Password
        </h1>
        <p className="text-xs text-slate-400 max-w-xs">
          Enter your registered email address and we&apos;ll transmit a secure recovery link.
        </p>
      </div>

      <ForgotPasswordForm />

      <div className="pt-2 text-center text-xs text-slate-400">
        Remembered your credentials?{" "}
        <Link
          href="/login"
          className="font-semibold text-cyan-400 hover:text-cyan-300 transition-colors hover:underline"
        >
          Sign in
        </Link>
      </div>
    </motion.div>
  );
}
