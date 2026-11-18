"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { type LoginFormValues, loginSchema } from "@investiq/validation";
import { ArrowRight, Eye, EyeOff, Loader2, Lock, Mail } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";

import { ApiError, authApi } from "../../../lib/auth-api";
import { ResendVerificationPanel } from "./ResendVerificationPanel";

export interface LoginFormProps {
  onSuccess: (accessToken: string) => void;
}

/**
 * LoginForm — Premium obsidian fintech sign-in form.
 * Features translucent input styling, floating focus states, password visibility toggle,
 * remember me checkbox, and a high-performance cyan/teal gradient action button.
 */
export function LoginForm({ onSuccess }: LoginFormProps) {
  const [serverError, setServerError] = useState<string | null>(null);
  const [showPassword, setShowPassword] = useState(false);
  const [rememberMe, setRememberMe] = useState(false);
  const [isMounted, setIsMounted] = useState(false);
  const [showResendPanel, setShowResendPanel] = useState(false);

  useEffect(() => {
    setIsMounted(true);
  }, []);

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors, isSubmitting },
  } = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: "",
      password: "",
    },
  });

  const watchedEmail = watch("email");

  const onSubmit = async (values: LoginFormValues) => {
    setServerError(null);
    const normalizedEmail = values.email.trim().toLowerCase();
    try {
      const result = await authApi.login({
        email: normalizedEmail,
        password: values.password,
      });
      if (rememberMe && typeof window !== "undefined") {
        localStorage.setItem("investiq_remember_email", normalizedEmail);
      }
      onSuccess(result.access_token);
    } catch (error) {
      if (error instanceof ApiError) {
        if (error.status === 0 || error.code === "NETWORK_ERROR") {
          setServerError(
            "Network error: unable to reach the authentication server. Please check your internet connection and try again."
          );
        } else if (error.status === 401) {
          setServerError(
            "Invalid email or password. Please verify your email spelling (check mobile autocorrect) or use Forgot Password."
          );
        } else if (error.status === 403) {
          setShowResendPanel(true);
          setServerError(
            error.message ||
              "Your email address is not verified yet. Request a fresh verification link below."
          );
        } else if (error.status === 429) {
          setServerError(
            error.message || "Too many login attempts. Please wait a few minutes and try again."
          );
        } else if (error.status >= 500) {
          setServerError(
            `Authentication service temporarily unavailable (HTTP ${error.status}). Please retry in a moment.`
          );
        } else {
          setServerError(error.message);
        }
      } else {
        setServerError("Unable to complete sign-in due to an unexpected error. Please try again.");
      }
    }
  };

  return (
    <form
      onSubmit={handleSubmit(onSubmit)}
      className="flex w-full flex-col gap-4"
      noValidate
      data-hydrated={isMounted ? "true" : undefined}
    >
      {/* Email Address Field */}
      <div className="flex flex-col gap-1.5">
        <label
          htmlFor="email"
          className="text-xs font-semibold tracking-wider uppercase text-slate-300"
        >
          Email Address
        </label>
        <div className="group relative flex items-center">
          <Mail
            className="pointer-events-none absolute left-3.5 h-4 w-4 text-slate-400 transition-colors duration-200 group-focus-within:text-cyan-400"
            aria-hidden="true"
          />
          <input
            id="email"
            type="email"
            inputMode="email"
            autoComplete="email"
            autoCapitalize="none"
            autoCorrect="off"
            spellCheck={false}
            placeholder="investor@investiq.ai"
            className={`h-11 w-full rounded-xl border bg-[#02070D]/75 pl-10 pr-3 text-sm text-slate-100 placeholder-slate-500 backdrop-blur-md transition-all duration-200 focus:outline-none ${
              errors.email
                ? "border-rose-500/80 focus:border-rose-400 focus:ring-1 focus:ring-rose-400/50 shadow-[0_0_12px_rgba(244,63,94,0.2)]"
                : "border-slate-700/70 hover:border-slate-600 focus:border-cyan-400 focus:ring-1 focus:ring-cyan-400/50 focus:shadow-[0_0_15px_rgba(0,240,255,0.2)]"
            }`}
            aria-invalid={errors.email ? "true" : "false"}
            aria-describedby={errors.email ? "email-error" : undefined}
            {...register("email")}
          />
        </div>
        {errors.email && (
          <p id="email-error" role="alert" className="text-xs font-medium text-rose-400">
            {errors.email.message}
          </p>
        )}
      </div>

      {/* Password Field */}
      <div className="flex flex-col gap-1.5">
        <label
          htmlFor="password"
          className="text-xs font-semibold tracking-wider uppercase text-slate-300"
        >
          Password
        </label>
        <div className="group relative flex items-center">
          <Lock
            className="pointer-events-none absolute left-3.5 h-4 w-4 text-slate-400 transition-colors duration-200 group-focus-within:text-cyan-400"
            aria-hidden="true"
          />
          <input
            id="password"
            type={showPassword ? "text" : "password"}
            autoComplete="current-password"
            autoCapitalize="none"
            autoCorrect="off"
            spellCheck={false}
            placeholder="••••••••••••"
            className={`h-11 w-full rounded-xl border bg-[#02070D]/75 pl-10 pr-10 text-sm text-slate-100 placeholder-slate-500 backdrop-blur-md transition-all duration-200 focus:outline-none ${
              errors.password
                ? "border-rose-500/80 focus:border-rose-400 focus:ring-1 focus:ring-rose-400/50 shadow-[0_0_12px_rgba(244,63,94,0.2)]"
                : "border-slate-700/70 hover:border-slate-600 focus:border-cyan-400 focus:ring-1 focus:ring-cyan-400/50 focus:shadow-[0_0_15px_rgba(0,240,255,0.2)]"
            }`}
            aria-invalid={errors.password ? "true" : "false"}
            aria-describedby={errors.password ? "password-error" : undefined}
            {...register("password")}
          />
          <button
            type="button"
            onClick={() => setShowPassword((prev) => !prev)}
            aria-label={showPassword ? "Hide entry" : "Show entry"}
            title={showPassword ? "Hide password" : "Show password"}
            className="absolute right-3 p-1 text-slate-400 hover:text-cyan-300 transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-cyan-400"
          >
            {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
          </button>
        </div>
        {errors.password && (
          <p id="password-error" role="alert" className="text-xs font-medium text-rose-400">
            {errors.password.message}
          </p>
        )}
      </div>

      {/* Remember Me & Forgot Password */}
      <div className="flex items-center justify-between pt-0.5">
        <label className="group flex items-center gap-2 cursor-pointer select-none">
          <input
            type="checkbox"
            checked={rememberMe}
            onChange={(e) => setRememberMe(e.target.checked)}
            className="h-4 w-4 rounded border-slate-700 bg-[#02070D]/90 text-cyan-400 accent-cyan-400 focus:ring-1 focus:ring-cyan-400/40"
          />
          <span className="text-xs text-slate-300 group-hover:text-slate-200 transition-colors">
            Remember me
          </span>
        </label>
        <Link
          href="/forgot-password"
          className="text-xs font-medium text-cyan-400 hover:text-cyan-300 transition-colors hover:underline"
        >
          Forgot Password?
        </Link>
      </div>

      {/* Server Error Alert Banner */}
      {serverError && (
        <div
          role="alert"
          className="flex items-start gap-2.5 rounded-xl border border-rose-500/30 bg-rose-950/30 p-3 text-xs text-rose-300 backdrop-blur-md"
        >
          <span className="shrink-0 text-rose-400 font-bold">✕</span>
          <p>{serverError}</p>
        </div>
      )}

      {/* Primary Submit Button */}
      <button
        type="submit"
        disabled={isSubmitting}
        className="group relative mt-1 flex h-11 w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-cyan-400 via-cyan-500 to-teal-400 text-slate-950 font-bold text-sm tracking-wide shadow-[0_0_20px_rgba(0,240,255,0.35)] transition-all duration-200 hover:-translate-y-0.5 hover:shadow-[0_0_30px_rgba(0,240,255,0.55)] active:translate-y-0 active:scale-[0.99] disabled:opacity-50 disabled:pointer-events-none disabled:hover:translate-y-0"
      >
        {isSubmitting ? (
          <>
            <Loader2 className="h-4 w-4 animate-spin text-slate-950" />
            <span>AUTHENTICATING…</span>
          </>
        ) : (
          <>
            <span>SIGN IN</span>
            <ArrowRight className="h-4 w-4 transition-transform duration-200 group-hover:translate-x-1" />
          </>
        )}
      </button>

      {/* Email Verification Recovery Toggle */}
      <div className="flex flex-col items-center gap-3 pt-1">
        <button
          type="button"
          onClick={() => setShowResendPanel((prev) => !prev)}
          className="text-xs font-medium text-cyan-400/90 hover:text-cyan-300 transition-colors hover:underline"
        >
          {showResendPanel ? "Hide Resend Verification" : "Resend Verification Email"}
        </button>

        {showResendPanel && (
          <ResendVerificationPanel
            initialEmail={watchedEmail}
            compact
            heading="Resend Verification Email"
            description="Registered already but didn't receive a working link? Request a fresh verification email below."
          />
        )}
      </div>
    </form>
  );
}
