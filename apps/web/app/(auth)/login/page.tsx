"use client";

import { motion } from "motion/react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense } from "react";

import { LoginForm } from "../../../features/auth/components/LoginForm";
import { SocialAuthButtons } from "../../../features/auth/components/SocialAuthButtons";
import { useAuthStore } from "../../../store/auth-store";

function LoginPageContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const setAccessToken = useAuthStore((state) => state.setAccessToken);

  const handleSuccess = (accessToken: string) => {
    setAccessToken(accessToken);
    const redirectTo = searchParams.get("redirectTo") ?? "/dashboard";
    router.push(redirectTo);
  };

  return (
    <motion.div
      initial={{ opacity: 0, x: -8 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.25, ease: "easeOut" }}
      className="flex w-full flex-col items-center gap-5"
    >
      {/* Title & Subheading */}
      <div className="flex flex-col items-center gap-1.5 text-center">
        <h1 className="text-2xl font-bold tracking-tight text-white">
          Welcome Back
        </h1>
        <p className="text-xs text-slate-400 max-w-xs">
          Sign in to continue your intelligent investment journey.
        </p>
      </div>

      {/* Main Credentials Form */}
      <LoginForm onSuccess={handleSuccess} />

      {/* Social Sign In (Google, Apple, GitHub) */}
      <SocialAuthButtons />

      {/* Route Switcher to Register */}
      <div className="pt-2 text-center text-xs text-slate-400">
        Don&apos;t have an account?{" "}
        <Link
          href="/register"
          aria-label="Sign up"
          className="font-semibold text-cyan-400 hover:text-cyan-300 transition-colors hover:underline"
        >
          Create Account
        </Link>
      </div>
    </motion.div>
  );
}

export default function LoginPage() {
  return (
    <Suspense>
      <LoginPageContent />
    </Suspense>
  );
}
