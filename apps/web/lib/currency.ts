/**
 * INVEST IQ — Centralized Currency & Financial Formatting Utility
 *
 * Ensures proper currency symbols and number grouping:
 * - Indian Equities (NSE/BSE, .NS/.BO): ₹ (INR) with Indian numbering system (e.g. ₹2,856.40, ₹1,25,000.00)
 * - US / International Equities: $ (USD) with standard grouping (e.g. $182.50)
 * - Strict type-safety, handles null/undefined/missing values gracefully.
 */

export const INDIAN_SYMBOLS = new Set([
  "RELIANCE",
  "RELIANCE.NS",
  "RELIANCE.BO",
  "TCS",
  "TCS.NS",
  "TCS.BO",
  "INFY",
  "INFY.NS",
  "INFY.BO",
  "HDFCBANK",
  "HDFCBANK.NS",
  "HDFCBANK.BO",
  "ICICIBANK",
  "ICICIBANK.NS",
  "ICICIBANK.BO",
  "WIPRO",
  "WIPRO.NS",
  "WIPRO.BO",
  "SBIN",
  "SBIN.NS",
  "LT",
  "LT.NS",
  "LT.BO",
  "BHARTIARTL.NS",
  "ITC.NS",
  "KOTAKBANK.NS",
  "HINDUNILVR",
  "HINDUNILVR.NS",
  "SUNPHARMA.NS",
  "TITAN.NS",
  "BAJFINANCE",
  "BAJFINANCE.NS",
  "MARUTI",
  "MARUTI.NS",
  "AXISBANK.NS",
  "HCLTECH.NS",
  "ASIANPAINT.NS",
  "ULTRACEMCO.NS",
  "NTPC.NS",
  "POWERGRID.NS",
  "TATASTEEL.NS",
  "ONGC.NS",
  "M&M.NS",
]);

/**
 * Resolves the appropriate ISO 4217 currency code for a given stock symbol or currency string.
 */
export function resolveCurrency(symbolOrCurrency?: string | null): string {
  if (!symbolOrCurrency) return "USD";

  const upper = symbolOrCurrency.trim().toUpperCase();

  // If already a recognized 3-letter currency code
  if (upper === "INR" || upper === "USD" || upper === "EUR" || upper === "GBP") {
    return upper;
  }

  // Symbol suffix check (.NS / .BO indicates Indian exchanges)
  if (upper.endsWith(".NS") || upper.endsWith(".BO")) {
    return "INR";
  }

  // Known Indian symbol check
  if (INDIAN_SYMBOLS.has(upper)) {
    return "INR";
  }

  return "USD";
}

/**
 * Returns the matching locale for the specified currency.
 * INR uses 'en-IN' for correct Indian numbering format (e.g. 1,00,000.00).
 */
export function getLocaleForCurrency(currency: string): string {
  return currency.toUpperCase() === "INR" ? "en-IN" : "en-US";
}

export interface FormatCurrencyOptions {
  minimumFractionDigits?: number;
  maximumFractionDigits?: number;
  showCurrencyCode?: boolean;
}

/**
 * Formats a monetary number with correct locale, symbol (₹ / $), and grouping.
 */
export function formatCurrency(
  value: number | string | null | undefined,
  currencyOrSymbol?: string | null,
  options: FormatCurrencyOptions = {}
): string {
  if (value === null || value === undefined || value === "") {
    return "—";
  }

  const num = typeof value === "number" ? value : Number.parseFloat(value);
  if (Number.isNaN(num)) {
    return "—";
  }

  const currency = resolveCurrency(currencyOrSymbol);
  const locale = getLocaleForCurrency(currency);

  const formatter = new Intl.NumberFormat(locale, {
    style: "currency",
    currency,
    minimumFractionDigits: options.minimumFractionDigits ?? 2,
    maximumFractionDigits: options.maximumFractionDigits ?? 2,
  });

  return formatter.format(num);
}

/**
 * Formats a price change value with a leading +/- and currency symbol.
 */
export function formatPriceChange(
  value: number | string | null | undefined,
  currencyOrSymbol?: string | null
): string {
  if (value === null || value === undefined || value === "") {
    return "—";
  }

  const num = typeof value === "number" ? value : Number.parseFloat(value);
  if (Number.isNaN(num)) {
    return "—";
  }

  const formatted = formatCurrency(Math.abs(num), currencyOrSymbol);
  if (num > 0) return `+${formatted}`;
  if (num < 0) return `-${formatted}`;
  return formatted;
}

/**
 * Formats a percentage change value.
 */
export function formatPercentChange(value: number | string | null | undefined): string {
  if (value === null || value === undefined || value === "") {
    return "—";
  }

  const num = typeof value === "number" ? value : Number.parseFloat(value);
  if (Number.isNaN(num)) {
    return "—";
  }

  const prefix = num > 0 ? "+" : "";
  return `${prefix}${num.toFixed(2)}%`;
}
