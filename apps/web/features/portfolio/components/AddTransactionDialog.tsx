"use client";
import { zodResolver } from "@hookform/resolvers/zod";
import { Button } from "@investiq/ui";
import {
  TRANSACTION_TYPES,
  type AddTransactionFormValues,
  addTransactionSchema,
} from "@investiq/validation";
import { AnimatePresence, motion } from "motion/react";
import { useState } from "react";
import { useForm } from "react-hook-form";

import { ApiError } from "../../../lib/auth-api";
import { marketDataApi } from "../../../lib/market-data-api";
import { StockSearch } from "../../market-data/components/StockSearch";
import { useAddTransaction } from "../hooks/useTransactions";
import { usePortfolioSummary } from "../hooks/usePortfolios";


export interface AddTransactionDialogProps {
  portfolioId: string;
  isOpen: boolean;
  onClose: () => void;
}

const TYPE_LABELS: Record<string, string> = {
  buy: "Buy",
  sell: "Sell",
  dividend: "Dividend",
  split: "Split",
  transfer_in: "Transfer In",
  transfer_out: "Transfer Out",
  deposit: "Deposit",
  withdrawal: "Withdrawal",
};

const INSTRUMENT_REQUIRED = new Set(["buy", "sell", "dividend", "split", "transfer_in", "transfer_out"]);
const QUANTITY_PRICE_REQUIRED = new Set(["buy", "sell", "dividend", "transfer_in"]);

/**
 * AddTransactionDialog — a single form covering all 8 ADR-0003 transaction
 * types, showing only the fields relevant to the selected type (mirrors
 * the backend's per-type validation in
 * apps/core-api/src/domain/portfolio/entities.py Transaction._validate()).
 */
export function AddTransactionDialog({ portfolioId, isOpen, onClose }: AddTransactionDialogProps) {
  const [serverError, setServerError] = useState<string | null>(null);
  const [selectedStock, setSelectedStock] = useState<{
    id: string;
    symbol: string;
    name: string;
  } | null>(null);
  const addTransaction = useAddTransaction(portfolioId);
  const { data: summary } = usePortfolioSummary(portfolioId);
  const availableCash = summary?.cash_balance ? Number.parseFloat(summary.cash_balance) : 0;
  const {
    register,
    handleSubmit,
    watch,
    reset,
    setValue,
    formState: { errors, isSubmitting },
  } = useForm<AddTransactionFormValues>({
    resolver: zodResolver(addTransactionSchema),
    defaultValues: { type: "buy", fees: "0" },
  });

  const selectedType = watch("type");
  const enteredQty = Number.parseFloat(watch("quantity") || "0") || 0;
  const enteredPrice = Number.parseFloat(watch("price") || "0") || 0;
  const enteredFees = Number.parseFloat(watch("fees") || "0") || 0;
  const totalCost = enteredQty * enteredPrice + enteredFees;
  const hasSummary = summary !== undefined;
  const isBuy = selectedType === "buy";
  const isInsufficientCash = isBuy && hasSummary && totalCost > availableCash;

  if (!isOpen) return null;

  const handleStockSelect = async (selected: unknown) => {
    try {
      const selObj = selected as { symbol?: string; id?: string } | null;
      const sym = typeof selected === "string" ? selected : selObj?.symbol || "";
      const res = await marketDataApi.searchInstruments(sym);
      const inst = res.items.find((i) => i.symbol.toUpperCase() === sym.toUpperCase()) || res.items[0];
      if (inst) {
        setSelectedStock({ id: inst.id, symbol: inst.symbol, name: inst.name });
        setValue("instrumentId", inst.id, { shouldValidate: true, shouldDirty: true });
        try {
          const q = await marketDataApi.getCurrentPrice(inst.symbol);
          if (q?.price) {
            setValue("price", String(Number.parseFloat(q.price).toFixed(2)), { shouldValidate: true });
          }
        } catch {
          // best effort
        }
      } else {
        const fallbackId = selObj?.id ? selObj.id : sym;
        setSelectedStock({ id: fallbackId, symbol: sym, name: sym });
        setValue("instrumentId", fallbackId, { shouldValidate: true, shouldDirty: true });
      }
    } catch {
      const selObj = selected as { symbol?: string; id?: string } | null;
      const fallbackId =
        selObj?.id
          ? selObj.id
          : typeof selected === "string"
          ? selected
          : "";
      setSelectedStock({ id: fallbackId, symbol: String(selected), name: String(selected) });
      setValue("instrumentId", fallbackId, { shouldValidate: true, shouldDirty: true });
    }
  };

  const onSubmit = async (values: AddTransactionFormValues) => {
    setServerError(null);
    try {
      await addTransaction.mutateAsync({
        type: values.type,
        executed_at: values.executedAt,
        instrument_id: values.instrumentId,
        quantity: values.quantity,
        price: values.price,
        fees: values.fees,
        split_ratio: values.splitRatio ? Number.parseFloat(values.splitRatio) : undefined,
        related_portfolio_id: values.relatedPortfolioId,
        cash_amount: values.cashAmount,
      });
      reset();
      setSelectedStock(null);
      onClose();
    } catch (error) {
      setServerError(error instanceof ApiError ? error.message : "Failed to add transaction.");
    }
  };

  return (
    <AnimatePresence>
      <motion.div
        role="dialog"
        aria-modal="true"
        aria-labelledby="add-transaction-title"
        className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
      >
        <motion.div
          initial={{ opacity: 0, scale: 0.96 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0, scale: 1 }}
          transition={{ duration: 0.2 }}
          className="w-full max-w-md rounded-lg bg-surface p-6 shadow-lg"
        >
          <h2 id="add-transaction-title" className="text-lg font-semibold text-text-primary">
            Add Transaction
          </h2>

          <form onSubmit={handleSubmit(onSubmit)} noValidate className="mt-4 flex flex-col gap-3">
            <div className="flex flex-col gap-1">
              <label htmlFor="type" className="text-sm font-medium text-text-primary">
                Transaction Type
              </label>
              <select
                id="type"
                className="h-11 rounded-md border border-primary-100 bg-surface px-3 text-text-primary"
                {...register("type")}
              >
                {TRANSACTION_TYPES.map((type) => (
                  <option key={type} value={type}>
                    {TYPE_LABELS[type]}
                  </option>
                ))}
              </select>
            </div>

            <div className="flex flex-col gap-1">
              <label htmlFor="executedAt" className="text-sm font-medium text-text-primary">
                Executed At
              </label>
              <input
                id="executedAt"
                type="datetime-local"
                className="h-11 rounded-md border border-primary-100 bg-surface px-3 text-text-primary"
                aria-invalid={errors.executedAt ? "true" : "false"}
                {...register("executedAt")}
              />
              {errors.executedAt && (
                <p role="alert" className="text-sm text-danger">
                  {errors.executedAt.message}
                </p>
              )}
            </div>

            {INSTRUMENT_REQUIRED.has(selectedType) && (
              <div className="flex flex-col gap-1">
                <label htmlFor="instrumentId" className="text-sm font-medium text-text-primary">
                  Instrument ID / Stock Search
                </label>

                <StockSearch onSelect={handleStockSelect} />

                {selectedStock && (
                  <div className="mt-1 flex items-center justify-between rounded-md border border-cyan-500/30 bg-cyan-950/30 px-3 py-1.5 text-xs">
                    <div className="flex items-center gap-2">
                      <span className="font-bold text-cyan-400">{selectedStock.symbol}</span>
                      <span className="text-text-secondary truncate max-w-[200px]">{selectedStock.name}</span>
                    </div>
                    <span className="rounded bg-cyan-500/20 px-1.5 py-0.5 text-[10px] font-mono text-cyan-300">Selected</span>
                  </div>
                )}

                {/* Accessible input for form validation and testing while keeping UI clean */}
                <input
                  id="instrumentId"
                  type="text"
                  className="sr-only"
                  tabIndex={-1}
                  {...register("instrumentId")}
                />

                {errors.instrumentId && (
                  <p role="alert" className="text-sm text-danger">
                    Please search and select a stock above.
                  </p>
                )}
              </div>
            )}

            {isBuy && (
              <div className="flex flex-col gap-2 rounded-lg bg-cyan-950/20 border border-cyan-500/20 p-2.5 text-xs font-mono">
                <div className="flex items-center justify-between">
                  <span className="text-text-secondary">Available Cash:</span>
                  <span className="font-bold text-cyan-300">
                    ₹{availableCash.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                  </span>
                </div>
                {totalCost > 0 && (
                  <div className="flex items-center justify-between border-t border-cyan-500/10 pt-1.5">
                    <span className="text-text-secondary">Estimated Total:</span>
                    <span className={`font-bold ${isInsufficientCash ? "text-rose-400" : "text-emerald-400"}`}>
                      ₹{totalCost.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                    </span>
                  </div>
                )}
              </div>
            )}

            {isInsufficientCash && (
              <div className="rounded-lg border border-rose-500/40 bg-rose-950/30 p-2.5 text-xs text-rose-300 font-mono">
                ⚠️ Insufficient cash (₹{availableCash.toFixed(2)}) for buy order of ₹{totalCost.toFixed(2)}. Please deposit simulated funds first.
              </div>
            )}

            {(QUANTITY_PRICE_REQUIRED.has(selectedType) || selectedType === "transfer_out") && (
              <div className="flex flex-col gap-1">
                <label htmlFor="quantity" className="text-sm font-medium text-text-primary">
                  Quantity
                </label>
                <input
                  id="quantity"
                  type="text"
                  inputMode="decimal"
                  className="h-11 rounded-md border border-primary-100 bg-surface px-3 text-text-primary"
                  aria-invalid={errors.quantity ? "true" : "false"}
                  {...register("quantity")}
                />
                {errors.quantity && (
                  <p role="alert" className="text-sm text-danger">
                    {errors.quantity.message}
                  </p>
                )}
              </div>
            )}

            {QUANTITY_PRICE_REQUIRED.has(selectedType) && (
              <div className="flex flex-col gap-1">
                <label htmlFor="price" className="text-sm font-medium text-text-primary">
                  Price per Share
                </label>
                <input
                  id="price"
                  type="text"
                  inputMode="decimal"
                  className="h-11 rounded-md border border-primary-100 bg-surface px-3 text-text-primary"
                  aria-invalid={errors.price ? "true" : "false"}
                  {...register("price")}
                />
                {errors.price && (
                  <p role="alert" className="text-sm text-danger">
                    {errors.price.message}
                  </p>
                )}
              </div>
            )}

            {selectedType === "split" && (
              <div className="flex flex-col gap-1">
                <label htmlFor="splitRatio" className="text-sm font-medium text-text-primary">
                  Split Ratio (e.g. 2 for a 2:1 split)
                </label>
                <input
                  id="splitRatio"
                  type="text"
                  inputMode="decimal"
                  className="h-11 rounded-md border border-primary-100 bg-surface px-3 text-text-primary"
                  aria-invalid={errors.splitRatio ? "true" : "false"}
                  {...register("splitRatio")}
                />
                {errors.splitRatio && (
                  <p role="alert" className="text-sm text-danger">
                    {errors.splitRatio.message}
                  </p>
                )}
              </div>
            )}

            {(selectedType === "deposit" || selectedType === "withdrawal") && (
              <div className="flex flex-col gap-1">
                <label htmlFor="cashAmount" className="text-sm font-medium text-text-primary">
                  Cash Amount
                </label>
                <input
                  id="cashAmount"
                  type="text"
                  inputMode="decimal"
                  className="h-11 rounded-md border border-primary-100 bg-surface px-3 text-text-primary"
                  aria-invalid={errors.cashAmount ? "true" : "false"}
                  {...register("cashAmount")}
                />
                {errors.cashAmount && (
                  <p role="alert" className="text-sm text-danger">
                    {errors.cashAmount.message}
                  </p>
                )}
              </div>
            )}

            {QUANTITY_PRICE_REQUIRED.has(selectedType) && (
              <div className="flex flex-col gap-1">
                <label htmlFor="fees" className="text-sm font-medium text-text-primary">
                  Fees (optional)
                </label>
                <input
                  id="fees"
                  type="text"
                  inputMode="decimal"
                  className="h-11 rounded-md border border-primary-100 bg-surface px-3 text-text-primary"
                  {...register("fees")}
                />
              </div>
            )}

            {serverError && (
              <p role="alert" className="rounded-md bg-danger/10 px-3 py-2 text-sm text-danger">
                {serverError}
              </p>
            )}

            <div className="mt-2 flex justify-end gap-2">
              <Button type="button" onClick={onClose} className="bg-transparent text-text-primary">
                Cancel
              </Button>
              <Button type="submit" disabled={isSubmitting || (isBuy && isInsufficientCash)}>
                {isSubmitting ? "Adding…" : isBuy && isInsufficientCash ? "Insufficient Cash" : "Add Transaction"}
              </Button>
            </div>
          </form>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
}
