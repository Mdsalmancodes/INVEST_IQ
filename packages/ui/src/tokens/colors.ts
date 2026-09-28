/**
 * Design tokens — Document 2 §6.3/§6.3a (post-review revision).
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
  cyanDark: "#00B8C8",
  teal: "#00FFC2",
  obsidian: "#02070D",
  cyberNavy: "#061521",
  purple: "#00F0FF",
  purpleLight: "#5CF7FF",
  purpleDeep: "#009BB0",
  white: "#FFFFFF",
  slate50: "#02070D",
  slate500: "#7EA2B6",
  slate400: "#94A3B8",
  slate900: "#02070D",
  emerald: "#00FFC2",
  emeraldDark: "#00E5AE",
  red: "#FF3366",
  amber: "#F59E0B",
} as const;

export const semanticTokens = {
  light: {
    "--color-background": "#02070D",
    "--color-surface": "rgba(6, 21, 33, 0.75)",
    "--color-text-primary": "#F1F9FD",
    "--color-text-secondary": "#7EA2B6",
    "--color-primary": "#00F0FF",
    "--color-success": "#00FFC2",
    "--glass-bg": "rgba(6, 21, 33, 0.65)",
    "--glass-bg-strong": "rgba(9, 28, 44, 0.85)",
    "--glass-border": "rgba(0, 240, 255, 0.18)",
    "--glass-shadow": "0 8px 32px rgba(0, 0, 0, 0.5), 0 0 20px rgba(0, 240, 255, 0.08)",
    "--gradient-wash":
      "radial-gradient(circle at 20% 0%, rgba(0, 240, 255, 0.12), transparent 45%), " +
      "radial-gradient(circle at 80% 25%, rgba(0, 255, 194, 0.08), transparent 40%)",
  },
  dark: {
    "--color-background": "#02070D",
    "--color-surface": "rgba(6, 21, 33, 0.75)",
    "--color-text-primary": "#F1F9FD",
    "--color-text-secondary": "#7EA2B6",
    "--color-primary": "#00F0FF",
    "--color-success": "#00FFC2",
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
