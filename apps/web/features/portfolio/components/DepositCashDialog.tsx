"use client";

import React, { useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import { Button } from "@investiq/ui";
import { useQueryClient } from "@tanstack/react-query";
import { portfolioApi } from "../../../lib/portfolio-api";
import { portfolioKeys } from "../hooks/usePortfolios";
import { Wallet, PlusCircle } from "lucide-react";

export interface DepositCashDialogProps {
  portfolioId: string;
  isOpen: boolean;
  onClose: () => void;
  currency?: string;
}

const PRESET_AMOUNTS = [50000, 100000, 500000, 1000000];

export function DepositCashDialog({
  portfolioId,
  isOpen,
  onClose,
  currency = "INR",
}: DepositCashDialogProps) {
  const queryClient = useQueryClient();
  const [amount, setAmount] = useState<string>("100000");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (!isOpen) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const val = Number.parseFloat(amount);
    if (isNaN(val) || val <= 0) {
      setError("Please enter a valid positive cash amount.");
      return;
    }

    setIsSubmitting(true);
    setError(null);
    try {
      await portfolioApi.addTransaction(portfolioId, {
        type: "deposit",
        executed_at: new Date().toISOString(),
        cash_amount: val.toFixed(2),
      });
      await queryClient.invalidateQueries({ queryKey: portfolioKeys.all });
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to deposit virtual cash.");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <AnimatePresence>
      <motion.div
        role="dialog"
        aria-modal="true"
        aria-labelledby="deposit-cash-title"
        className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
      >
        <motion.div
          initial={{ opacity: 0, scale: 0.96 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0, scale: 1 }}
          transition={{ duration: 0.2 }}
          className="w-full max-w-md rounded-2xl border border-cyan-500/20 bg-[#061521] p-6 shadow-2xl"
        >
          <div className="flex items-center gap-3 border-b border-cyan-500/15 pb-4">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-cyan-950/60 border border-cyan-500/30 text-cyan-400">
              <Wallet className="h-5 w-5" />
            </div>
            <div>
              <h2 id="deposit-cash-title" className="text-base font-bold text-white">
                Deposit Virtual Cash
              </h2>
              <p className="text-xs font-mono text-text-secondary">
                Simulated capital for paper trading risk testing
              </p>
            </div>
          </div>

          <form onSubmit={handleSubmit} className="mt-4 flex flex-col gap-4">
            {/* Quick Presets */}
            <div className="flex flex-col gap-1.5">
              <label className="text-xs font-mono uppercase text-text-secondary">
                Quick Selection ({currency})
              </label>
              <div className="grid grid-cols-2 gap-2">
                {PRESET_AMOUNTS.map((p) => (
                  <button
                    key={p}
                    type="button"
                    onClick={() => setAmount(String(p))}
                    className={`rounded-xl border px-3 py-2 text-xs font-mono font-bold transition-all ${
                      amount === String(p)
                        ? "border-cyan-400 bg-cyan-500/20 text-cyan-300"
                        : "border-cyan-500/10 bg-[#020b14] text-slate-300 hover:border-cyan-500/30"
                    }`}
                  >
                    +₹{p.toLocaleString("en-IN")}
                  </button>
                ))}
              </div>
            </div>

            {/* Custom Amount */}
            <div className="flex flex-col gap-1.5">
              <label htmlFor="customAmount" className="text-xs font-mono uppercase text-text-secondary">
                Deposit Amount ({currency})
              </label>
              <input
                id="customAmount"
                type="number"
                min="1"
                step="any"
                value={amount}
                onChange={(e) => setAmount(e.target.value)}
                className="h-11 rounded-xl border border-cyan-500/20 bg-[#020b14] px-3 font-mono text-sm text-white focus:border-cyan-400 focus:outline-none"
                placeholder="Enter deposit amount"
              />
            </div>

            {error && (
              <p role="alert" className="rounded-lg bg-rose-950/30 border border-rose-500/30 p-2.5 text-xs text-rose-300 font-mono">
                {error}
              </p>
            )}

            <div className="mt-2 flex justify-end gap-2">
              <Button type="button" onClick={onClose} className="bg-transparent text-slate-400 hover:text-white">
                Cancel
              </Button>
              <Button type="submit" disabled={isSubmitting} className="bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-bold">
                {isSubmitting ? "Depositing…" : "Confirm Deposit"}
              </Button>
            </div>
          </form>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
}

