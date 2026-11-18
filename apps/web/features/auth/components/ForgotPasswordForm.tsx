"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { type ForgotPasswordFormValues, forgotPasswordSchema } from "@investiq/validation";
import { ArrowRight, Loader2, Mail } from "lucide-react";
import { motion } from "motion/react";
import { useState } from "react";
import { useForm } from "react-hook-form";

import { ApiError, authApi } from "../../../lib/auth-api";

export function ForgotPasswordForm() {
  const [serverError, setServerError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<ForgotPasswordFormValues>({
    resolver: zodResolver(forgotPasswordSchema),
  });

  const onSubmit = async (values: ForgotPasswordFormValues) => {
    setServerError(null);
    setSuccessMessage(null);
    try {
      const result = await authApi.requestPasswordReset(values.email);
      setSuccessMessage(result.message);
    } catch (error) {
      if (error instanceof ApiError) {
        setServerError(error.message);
      } else {
        setServerError("Something went wrong. Please try again.");
      }
    }
  };

  if (successMessage) {
    return (
      <motion.div
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
        role="status"
        className="w-full rounded-xl border border-emerald-500/30 bg-emerald-950/30 p-4 text-xs text-emerald-300 backdrop-blur-md text-center"
      >
        <p className="font-semibold text-emerald-400 mb-1">Check your inbox</p>
        <p>{successMessage}</p>
      </motion.div>
    );
  }

  return (
    <form
      onSubmit={handleSubmit(onSubmit)}
      className="flex w-full flex-col gap-4"
      noValidate
    >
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

      {serverError && (
        <div
          role="alert"
          className="flex items-start gap-2.5 rounded-xl border border-rose-500/30 bg-rose-950/30 p-3 text-xs text-rose-300 backdrop-blur-md"
        >
          <span className="shrink-0 text-rose-400 font-bold">✕</span>
          <p>{serverError}</p>
        </div>
      )}

      <button
        type="submit"
        disabled={isSubmitting}
        className="group relative mt-1 flex h-11 w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-cyan-400 via-cyan-500 to-teal-400 text-slate-950 font-bold text-sm tracking-wide shadow-[0_0_20px_rgba(0,240,255,0.35)] transition-all duration-200 hover:-translate-y-0.5 hover:shadow-[0_0_30px_rgba(0,240,255,0.55)] active:translate-y-0 active:scale-[0.99] disabled:opacity-50 disabled:pointer-events-none disabled:hover:translate-y-0"
      >
        {isSubmitting ? (
          <>
            <Loader2 className="h-4 w-4 animate-spin text-slate-950" />
            <span>SENDING RESET LINK…</span>
          </>
        ) : (
          <>
            <span>SEND RESET LINK</span>
            <ArrowRight className="h-4 w-4 transition-transform duration-200 group-hover:translate-x-1" />
          </>
        )}
      </button>
    </form>
  );
}
