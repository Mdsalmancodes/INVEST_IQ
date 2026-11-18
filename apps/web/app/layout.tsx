import type { Metadata, Viewport } from "next";

import "../styles/globals.css";

import {
  APP_BRAND_TERMINAL_LABEL,
  APP_RELEASE_TAG,
  APP_VERSION,
} from "../lib/app-version";
import { Providers } from "./providers";

const SITE_URL = "https://investiq.app";

export const metadata: Metadata = {
  title: APP_BRAND_TERMINAL_LABEL,
  applicationName: APP_BRAND_TERMINAL_LABEL,
  description: "AI-powered investment intelligence platform.",
  metadataBase: new URL(SITE_URL),
  openGraph: {
    title: APP_BRAND_TERMINAL_LABEL,
    description: "AI-powered investment intelligence platform.",
    url: SITE_URL,
    siteName: APP_BRAND_TERMINAL_LABEL,
    type: "website",
  },
  twitter: {
    card: "summary_large_image",
    title: APP_BRAND_TERMINAL_LABEL,
    description: "AI-powered investment intelligence platform.",
  },
  other: {
    "application-version": APP_VERSION,
    "release-tag": APP_RELEASE_TAG,
  },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
};

/**
 * Immediate anti-flash inline script executed before DOM rendering.
 * Reads user's stored theme preference from localStorage (defaults to dark mode
 * per INVEST IQ's signature financial terminal aesthetic).
 */
const themeScript = `
(function() {
  try {
    var stored = localStorage.getItem('investiq-theme');
    var isDark = stored ? stored === 'dark' : true;
    var root = document.documentElement;
    if (isDark) {
      root.classList.add('dark');
      root.classList.remove('light');
      root.style.colorScheme = 'dark';
    } else {
      root.classList.remove('dark');
      root.classList.add('light');
      root.style.colorScheme = 'light';
    }
  } catch (e) {}
})();
`;

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeScript }} />
      </head>
      <body className="bg-background text-text-primary antialiased selection:bg-primary/30 selection:text-primary">
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
