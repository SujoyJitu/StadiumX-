import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  /* config options here */
  // Keep a running dev server's chunks separate from production build output.
  distDir: process.env.NODE_ENV === "development" ? ".next-dev" : ".next",
  cacheComponents: true,
  partialPrefetching: true,
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
