"use client";

import { motion } from "motion/react";
import Link from "next/link";
import { useState } from "react";

import { RegisterForm } from "../../../features/auth/components/RegisterForm";
import { SocialAuthButtons } from "../../../features/auth/components/SocialAuthButtons";
import { VerifyEmailNotice } from "../../../features/auth/components/VerifyEmailNotice";

export default function RegisterPage() {
  const [registeredEmail, setRegisteredEmail] = useState<string | null>(null);

  if (registeredEmail) {
    return <VerifyEmailNotice email={registeredEmail} />;
  }

  return (
    <motion.div
      initial={{ opacity: 0, x: 8 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.25, ease: "easeOut" }}
      className="flex w-full flex-col items-center gap-4"
    >
      {/* Title & Subheading */}
      <div className="flex flex-col items-center gap-1.5 text-center">
        <h1 className="text-2xl font-bold tracking-tight text-white">
          Create Your Account
        </h1>
        <p className="text-xs text-slate-400 max-w-xs">
          Start your journey with AI-powered investment intelligence.
        </p>
      </div>

      {/* Main Registration Form */}
      <RegisterForm onSuccess={setRegisteredEmail} />

      {/* Social Sign Up (Google, Apple, GitHub) */}
      <SocialAuthButtons />

      {/* Route Switcher to Login */}
      <div className="pt-1 text-center text-xs text-slate-400">
        Already have an account?{" "}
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
