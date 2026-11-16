/**
 * Design tokens — Document 2 §6.3/§6.3a.
 *
 * `brandPalette` holds raw hex values (source of truth for the brand).
 * `semanticTokens` maps palette values to light/dark CSS variable pairs —
 * components reference `--color-*` variables (via Tailwind's `bg-background`,
 * `text-text-primary`, etc. per tailwind.preset.js), never raw hex, so theme
 * switching is a CSS-variable swap, not a component rewrite.
 */

export const brandPalette = {
  cyan: "#00F0FF",
  cyanLight: "#5CF7FF",
  cyanDark: "#0891B2",
  teal: "#00FFC2",
  obsidian: "#02070D",
  cyberNavy: "#061521",
  purple: "#00F0FF",
  purpleLight: "#5CF7FF",
  purpleDeep: "#009BB0",
  white: "#FFFFFF",
  slate50: "#F8FAFC",
  slate100: "#F1F5F9",
  slate200: "#E2E8F0",
  slate400: "#94A3B8",
  slate500: "#64748B",
  slate900: "#0F172A",
  emerald: "#059669",
  emeraldNeon: "#00FFC2",
  red: "#DC2626",
  redNeon: "#FF3366",
  amber: "#D97706",
  amberNeon: "#F59E0B",
} as const;

export const semanticTokens = {
  light: {
    "--color-background": "#F8FAFC",
    "--color-surface": "#FFFFFF",
    "--color-text-primary": "#0F172A",
    "--color-text-secondary": "#64748B",
    "--color-primary": "#0891B2",
    "--color-success": "#059669",
    "--color-danger": "#DC2626",
    "--color-warning": "#D97706",
    "--color-border": "#E2E8F0",
    "--glass-bg": "rgba(255, 255, 255, 0.92)",
    "--glass-bg-strong": "rgba(255, 255, 255, 0.98)",
    "--glass-border": "rgba(226, 232, 240, 0.85)",
    "--glass-shadow": "0 4px 20px -2px rgba(15, 23, 42, 0.06), 0 1px 3px rgba(15, 23, 42, 0.04)",
    "--gradient-wash":
      "radial-gradient(circle at 15% 0%, rgba(8, 145, 178, 0.06), transparent 45%), " +
      "radial-gradient(circle at 85% 20%, rgba(5, 150, 105, 0.05), transparent 40%), " +
      "radial-gradient(circle at 50% 100%, rgba(8, 145, 178, 0.03), transparent 50%)",
  },
  dark: {
    "--color-background": "#02070D",
    "--color-surface": "rgba(6, 21, 33, 0.75)",
    "--color-text-primary": "#F1F9FD",
    "--color-text-secondary": "#7EA2B6",
    "--color-primary": "#00F0FF",
    "--color-success": "#00FFC2",
    "--color-danger": "#FF3366",
    "--color-warning": "#F59E0B",
    "--color-border": "rgba(0, 240, 255, 0.18)",
    "--glass-bg": "rgba(6, 21, 33, 0.65)",
    "--glass-bg-strong": "rgba(9, 28, 44, 0.85)",
    "--glass-border": "rgba(0, 240, 255, 0.22)",
    "--glass-shadow": "0 8px 32px rgba(0, 0, 0, 0.6), 0 0 24px rgba(0, 240, 255, 0.12)",
    "--gradient-wash":
      "radial-gradient(circle at 20% 0%, rgba(0, 240, 255, 0.15), transparent 50%), " +
      "radial-gradient(circle at 80% 30%, rgba(0, 255, 194, 0.10), transparent 45%)",
  },
} as const;

export type ThemeMode = keyof typeof semanticTokens;
