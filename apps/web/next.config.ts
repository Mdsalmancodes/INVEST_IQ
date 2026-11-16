import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  distDir: process.env.NEXT_DIST_DIR || ".next",
  transpilePackages: ["@investiq/ui", "motion"],

  ...(process.platform !== "win32" && {
    // Standalone output — minimal runtime image per Document 7 §17.3.
    output: "standalone",
  }),
};

export default nextConfig;