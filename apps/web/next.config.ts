import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  transpilePackages: ["@investiq/ui"],

  ...(process.platform !== "win32" && {
    // Standalone output — minimal runtime image per Document 7 §17.3.
    output: "standalone",
  }),
};

export default nextConfig;