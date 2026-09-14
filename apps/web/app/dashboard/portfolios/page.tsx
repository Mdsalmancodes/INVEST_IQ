"use client";

import { Card } from "@investiq/ui";
import {
  createPortfolioSchema,
  type CreatePortfolioFormValues,
} from "@investiq/validation";
import { zodResolver } from "@hookform/resolvers/zod";
import { motion } from "motion/react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";

import { MagneticButton } from "../../../features/dashboard-shell/components/MagneticButton";
import {
  useCreatePortfolio,
  usePortfolios,
} from "../../../features/portfolio/hooks/usePortfolios";
import { ApiError } from "../../../lib/auth-api";
import { useAuthStore } from "../../../store/auth-store";

/**
 * Portfolio list dashboard.
 *
 * Client-side auth guard:
 * redirects to /login when the user is not authenticated.
 */
export default function PortfoliosPage() {
  const router = useRouter();

  const isAuthenticated = useAuthStore(
    (state) => state.isAuthenticated,
  );
  const isBootstrapping = useAuthStore(
    (state) => state.isBootstrapping,
  );

  const { data, isLoading, isError, error } = usePortfolios();
  const createPortfolio = useCreatePortfolio();

  const [serverError, setServerError] = useState<string | null>(null);
  const [showCreateForm, setShowCreateForm] = useState(false);

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<CreatePortfolioFormValues>({
    resolver: zodResolver(createPortfolioSchema),
    defaultValues: {
      name: "",
      baseCurrency: "INR",
      isPaper: true,
    },
  });

  useEffect(() => {
    if (!isBootstrapping && !isAuthenticated) {
      router.replace(
        "/login?redirectTo=%2Fdashboard%2Fportfolios",
      );
    }
  }, [isAuthenticated, isBootstrapping, router]);

  if (isBootstrapping || !isAuthenticated) {
    return null;
  }

  const onCreate = async (values: CreatePortfolioFormValues) => {
    setServerError(null);

    try {
      await createPortfolio.mutateAsync({
        name: values.name,
        base_currency: values.baseCurrency,
        is_paper: values.isPaper,
      });

      reset({
        name: "",
        baseCurrency: "INR",
        isPaper: true,
      });

      setShowCreateForm(false);
    } catch (err) {
      setServerError(
        err instanceof ApiError
          ? err.message
          : "Failed to create portfolio.",
      );
    }
  };

  return (
    <main className="min-h-screen bg-background px-4 py-8">
      <div className="mx-auto max-w-4xl">
        {/* Header */}
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-semibold text-text-primary">
            Your Portfolios
          </h1>

          <MagneticButton
            onClick={() => {
              setServerError(null);
              setShowCreateForm((value) => !value);
            }}
          >
            {showCreateForm ? "Cancel" : "New Portfolio"}
          </MagneticButton>
        </div>

        {/* Create Portfolio Form */}
        {showCreateForm && (
          <motion.form
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            onSubmit={handleSubmit(onCreate)}
            noValidate
            className="glass mt-4 flex flex-col gap-4 rounded-lg p-5"
          >
            {/* Portfolio Name */}
            <div className="flex flex-col gap-1">
              <label
                htmlFor="name"
                className="text-sm font-medium text-text-primary"
              >
                Portfolio Name
              </label>

              <input
                id="name"
                type="text"
                placeholder="e.g. My Indian Portfolio"
                autoComplete="off"
                className="h-11 rounded-md border border-primary-100 bg-surface px-3 text-text-primary outline-none transition focus:border-primary focus:ring-2 focus:ring-primary/20"
                aria-invalid={errors.name ? "true" : "false"}
                aria-describedby={errors.name ? "name-error" : undefined}
                {...register("name")}
              />

              {errors.name && (
                <p
                  id="name-error"
                  role="alert"
                  className="text-sm text-danger"
                >
                  {errors.name.message}
                </p>
              )}
            </div>

            {/* Base Currency */}
            <div className="flex flex-col gap-1">
              <label
                htmlFor="baseCurrency"
                className="text-sm font-medium text-text-primary"
              >
                Base Currency
              </label>

              <select
                id="baseCurrency"
                className="h-11 rounded-md border border-primary-100 bg-surface px-3 text-text-primary outline-none transition focus:border-primary focus:ring-2 focus:ring-primary/20"
                aria-invalid={
                  errors.baseCurrency ? "true" : "false"
                }
                aria-describedby={
                  errors.baseCurrency
                    ? "base-currency-error"
                    : undefined
                }
                {...register("baseCurrency")}
              >
                <option value="INR">INR — Indian Rupee</option>
                <option value="USD">USD — US Dollar</option>
                <option value="EUR">EUR — Euro</option>
                <option value="GBP">GBP — British Pound</option>
              </select>

              {errors.baseCurrency && (
                <p
                  id="base-currency-error"
                  role="alert"
                  className="text-sm text-danger"
                >
                  {errors.baseCurrency.message}
                </p>
              )}

              <p className="text-xs text-text-secondary">
                Currency used to display portfolio values, gains,
                losses, and transactions.
              </p>
            </div>

            {/* Server Error */}
            {serverError && (
              <p
                role="alert"
                className="rounded-md bg-danger/10 px-3 py-2 text-sm text-danger"
              >
                {serverError}
              </p>
            )}

            {/* Submit */}
            <MagneticButton
              type="submit"
              disabled={isSubmitting}
              className="self-end"
            >
              {isSubmitting ? "Creating…" : "Create Portfolio"}
            </MagneticButton>
          </motion.form>
        )}

        {/* Portfolio List */}
        <div className="mt-6">
          {isLoading && (
            <div
              role="status"
              aria-live="polite"
              className="flex flex-col gap-3"
            >
              {Array.from({ length: 3 }).map((_, index) => (
                <Card
                  key={index}
                  className="h-16 animate-pulse bg-primary-50"
                  aria-hidden="true"
                />
              ))}

              <span className="sr-only">
                Loading portfolios…
              </span>
            </div>
          )}

          {isError && (
            <Card
              role="alert"
              className="border-danger/40 bg-danger/5 text-danger"
            >
              Failed to load portfolios
              {error instanceof Error
                ? `: ${error.message}`
                : "."}
            </Card>
          )}

          {data && data.items.length === 0 && (
            <Card className="flex flex-col items-center gap-2 py-12 text-center">
              <p className="text-lg font-medium text-text-primary">
                No portfolios yet
              </p>

              <p className="text-sm text-text-secondary">
                Create your first portfolio to start tracking
                investments.
              </p>
            </Card>
          )}

          {data && data.items.length > 0 && (
            <div className="flex flex-col gap-3">
              {data.items.map((portfolio, index) => (
                <motion.div
                  key={portfolio.id}
                  initial={{ opacity: 0, y: 12 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{
                    duration: 0.3,
                    delay: index * 0.05,
                  }}
                >
                  <Link
                    href={`/dashboard/portfolios/${portfolio.id}`}
                  >
                    <Card className="flex items-center justify-between transition-all duration-300 hover:-translate-y-0.5 hover:shadow-lg">
                      <div>
                        <p className="font-medium text-text-primary">
                          {portfolio.name}
                        </p>

                        <p className="text-sm text-text-secondary">
                          {portfolio.base_currency} ·{" "}
                          {portfolio.is_paper ? "Paper" : "Live"}
                        </p>
                      </div>
                    </Card>
                  </Link>
                </motion.div>
              ))}
            </div>
          )}
        </div>
      </div>
    </main>
  );
}