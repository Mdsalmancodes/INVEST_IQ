/**
 * Centralized application release configuration for INVEST IQ.
 *
 * Single source of truth for navbar, dashboard, footer, landing page, legal pages,
 * and Next.js HTML metadata.
 *
 * Independent API versions (e.g., Core API v1.0, /api/v1) and ML model version tags
 * are intentionally governed separately and must NOT be coupled to this module.
 */
export const APP_VERSION = "2.7.0" as const;
export const APP_VERSION_TAG = `v${APP_VERSION}` as const;
export const APP_RELEASE_TAG = `v${APP_VERSION}-scientific-verified` as const;
export const APP_TERMINAL_LABEL = `TERMINAL V${APP_VERSION}` as const;
export const APP_BRAND_TERMINAL_LABEL = `INVEST IQ ${APP_TERMINAL_LABEL}` as const;

