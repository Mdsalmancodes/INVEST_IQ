"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { type RegisterFormValues, registerSchema } from "@investiq/validation";
import { ArrowRight, Eye, EyeOff, Loader2, Lock, Mail, User } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";

import { ApiError, authApi } from "../../../lib/auth-api";
import { PasswordStrengthMeter } from "./PasswordStrengthMeter";
import { ResendVerificationPanel } from "./ResendVerificationPanel";

export interface RegisterFormProps {
  onSuccess: (email: string) => void;
}

/**
 * RegisterForm — Premium obsidian fintech registration form.
 * Full Name, Email, Password, Confirm Password, Password Strength Meter,
 * Terms of Service agreement checkbox, and cybernetic action button.
 */
export function RegisterForm({ onSuccess }: RegisterFormProps) {
  const [serverError, setServerError] = useState<string | null>(null);
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [agreeTerms, setAgreeTerms] = useState(true);
  const [termsError, setTermsError] = useState<string | null>(null);
  const [isMounted, setIsMounted] = useState(false);
  const [duplicateEmail, setDuplicateEmail] = useState<string | null>(null);

  useEffect(() => {
    setIsMounted(true);
  }, []);

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors, isSubmitting },
  } = useForm<RegisterFormValues>({
    resolver: zodResolver(registerSchema),
    defaultValues: {
      fullName: "",
      email: "",
      password: "",
      confirmPassword: "",
    },
  });

  const passwordValue = watch("password") ?? "";

  const onSubmit = async (values: RegisterFormValues) => {
    setServerError(null);
    setTermsError(null);
    setDuplicateEmail(null);

    if (!agreeTerms) {
      setTermsError("You must agree to the Terms of Service and Privacy Policy.");
      return;
    }

    const normalizedEmail = values.email.trim().toLowerCase();

    try {
      await authApi.register({
        email: normalizedEmail,
        password: values.password,
        full_name: values.fullName,
      });
      onSuccess(normalizedEmail);
    } catch (error) {
      if (error instanceof ApiError) {
        if (error.status === 409) {
          setDuplicateEmail(normalizedEmail);
        }
        setServerError(error.message);
      } else {
        setServerError("Something went wrong. Please try again.");
      }
    }
  };

  return (
    <form
      onSubmit={handleSubmit(onSubmit)}
      className="flex w-full flex-col gap-3.5"
      noValidate
      data-hydrated={isMounted ? "true" : undefined}
    >
      {/* Full Name */}
      <div className="flex flex-col gap-1">
        <label
          htmlFor="fullName"
          className="text-xs font-semibold tracking-wider uppercase text-slate-300"
        >
          Full Name
        </label>
        <div className="group relative flex items-center">
          <User
            className="pointer-events-none absolute left-3.5 h-4 w-4 text-slate-400 transition-colors duration-200 group-focus-within:text-cyan-400"
            aria-hidden="true"
          />
          <input
            id="fullName"
            type="text"
            autoComplete="name"
            placeholder="Jane Investor"
            className={`h-10 w-full rounded-xl border bg-[#02070D]/75 pl-10 pr-3 text-sm text-slate-100 placeholder-slate-500 backdrop-blur-md transition-all duration-200 focus:outline-none ${
              errors.fullName
                ? "border-rose-500/80 focus:border-rose-400 focus:ring-1 focus:ring-rose-400/50 shadow-[0_0_12px_rgba(244,63,94,0.2)]"
                : "border-slate-700/70 hover:border-slate-600 focus:border-cyan-400 focus:ring-1 focus:ring-cyan-400/50 focus:shadow-[0_0_15px_rgba(0,240,255,0.2)]"
            }`}
            aria-invalid={errors.fullName ? "true" : "false"}
            aria-describedby={errors.fullName ? "fullName-error" : undefined}
            {...register("fullName")}
          />
        </div>
        {errors.fullName && (
          <p id="fullName-error" role="alert" className="text-xs font-medium text-rose-400">
            {errors.fullName.message}
          </p>
        )}
      </div>

      {/* Email */}
      <div className="flex flex-col gap-1">
        <label
          htmlFor="email"
          className="text-xs font-semibold tracking-wider uppercase text-slate-300"
        >
          Email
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
            className={`h-10 w-full rounded-xl border bg-[#02070D]/75 pl-10 pr-3 text-sm text-slate-100 placeholder-slate-500 backdrop-blur-md transition-all duration-200 focus:outline-none ${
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

      {/* Password */}
      <div className="flex flex-col gap-1">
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
            autoComplete="new-password"
            autoCapitalize="none"
            autoCorrect="off"
            spellCheck={false}
            placeholder="At least 10 characters"
            className={`h-10 w-full rounded-xl border bg-[#02070D]/75 pl-10 pr-10 text-sm text-slate-100 placeholder-slate-500 backdrop-blur-md transition-all duration-200 focus:outline-none ${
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
        <PasswordStrengthMeter password={passwordValue} />
        {errors.password && (
          <p id="password-error" role="alert" className="text-xs font-medium text-rose-400">
            {errors.password.message}
          </p>
        )}
      </div>

      {/* Confirm Password */}
      <div className="flex flex-col gap-1">
        <label
          htmlFor="confirmPassword"
          className="text-xs font-semibold tracking-wider uppercase text-slate-300"
        >
          Confirm Password
        </label>
        <div className="group relative flex items-center">
          <Lock
            className="pointer-events-none absolute left-3.5 h-4 w-4 text-slate-400 transition-colors duration-200 group-focus-within:text-cyan-400"
            aria-hidden="true"
          />
          <input
            id="confirmPassword"
            type={showConfirmPassword ? "text" : "password"}
            autoComplete="new-password"
            placeholder="Re-enter your password"
            className={`h-10 w-full rounded-xl border bg-[#02070D]/75 pl-10 pr-10 text-sm text-slate-100 placeholder-slate-500 backdrop-blur-md transition-all duration-200 focus:outline-none ${
              errors.confirmPassword
                ? "border-rose-500/80 focus:border-rose-400 focus:ring-1 focus:ring-rose-400/50 shadow-[0_0_12px_rgba(244,63,94,0.2)]"
                : "border-slate-700/70 hover:border-slate-600 focus:border-cyan-400 focus:ring-1 focus:ring-cyan-400/50 focus:shadow-[0_0_15px_rgba(0,240,255,0.2)]"
            }`}
            aria-invalid={errors.confirmPassword ? "true" : "false"}
            aria-describedby={errors.confirmPassword ? "confirmPassword-error" : undefined}
            {...register("confirmPassword")}
          />
          <button
            type="button"
            onClick={() => setShowConfirmPassword((prev) => !prev)}
            aria-label={showConfirmPassword ? "Hide entry" : "Show entry"}
            title={showConfirmPassword ? "Hide password" : "Show password"}
            className="absolute right-3 p-1 text-slate-400 hover:text-cyan-300 transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-cyan-400"
          >
            {showConfirmPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
          </button>
        </div>
        {errors.confirmPassword && (
          <p
            id="confirmPassword-error"
            role="alert"
            className="text-xs font-medium text-rose-400"
          >
            {errors.confirmPassword.message}
          </p>
        )}
      </div>

      {/* Terms of Service & Privacy Policy Checkbox */}
      <div className="flex flex-col gap-1 pt-1">
        <label className="group flex items-start gap-2.5 cursor-pointer select-none">
          <input
            type="checkbox"
            checked={agreeTerms}
            onChange={(e) => {
              setAgreeTerms(e.target.checked);
              if (e.target.checked) setTermsError(null);
            }}
            className="mt-0.5 h-4 w-4 rounded border-slate-700 bg-[#02070D]/90 text-cyan-400 accent-cyan-400 focus:ring-1 focus:ring-cyan-400/40 shrink-0"
          />
          <span className="text-xs text-slate-300 leading-snug">
            I agree to the{" "}
            <Link
              href="/terms"
              target="_blank"
              className="text-cyan-400 hover:text-cyan-300 underline underline-offset-2"
              onClick={(e) => e.stopPropagation()}
            >
              Terms of Service
            </Link>{" "}
            and{" "}
            <Link
              href="/privacy"
              target="_blank"
              className="text-cyan-400 hover:text-cyan-300 underline underline-offset-2"
              onClick={(e) => e.stopPropagation()}
            >
              Privacy Policy
            </Link>
          </span>
        </label>
        {termsError && (
          <p role="alert" className="text-xs font-medium text-rose-400">
            {termsError}
          </p>
        )}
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

      {/* Existing Unverified Account Recovery */}
      {duplicateEmail && (
        <ResendVerificationPanel
          initialEmail={duplicateEmail}
          compact
          heading="Need a Fresh Verification Link?"
          description="If you already registered and haven't verified your email yet, request a new link below without changing your password."
        />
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
            <span>CREATING ACCOUNT…</span>
          </>
        ) : (
          <>
            <span>CREATE ACCOUNT</span>
            <ArrowRight className="h-4 w-4 transition-transform duration-200 group-hover:translate-x-1" />
          </>
        )}
      </button>
    </form>
  );
}
