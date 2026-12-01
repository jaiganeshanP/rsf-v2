import path from "node:path";
import type { NextConfig } from "next";
import { PHASE_DEVELOPMENT_SERVER } from "next/constants";

const nextConfig = (phase: string): NextConfig => ({
  reactStrictMode: true,
  output: "standalone",
  experimental: {
    // The API rewrite clones multipart request bodies and waits for validation.
    middlewareClientMaxBodySize: "160mb",
    proxyTimeout: 600_000,
  },
  eslint: {
    ignoreDuringBuilds: true,
  },
  transpilePackages: ["framer-motion", "motion-dom"],
  outputFileTracingRoot: path.resolve(__dirname),
  distDir: process.env.NEXT_DIST_DIR || (phase === PHASE_DEVELOPMENT_SERVER ? ".next-dev" : ".next"),
  allowedDevOrigins: [
    "localhost:3000",
    "localhost:3001",
    "127.0.0.1:3000",
    "127.0.0.1:3001",
    "127.0.0.1:3028",
    "127.0.0.1:3030",
    "192.168.1.16:3000",
    "192.168.1.16:3001",
    "192.168.1.16",
  ],
  async headers() {
    return [
      {
        source: "/:path*",
        headers: [
          { key: "X-Frame-Options", value: "SAMEORIGIN" },
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
          { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" },
        ],
      },
    ];
  },
  async rewrites() {
    const proxyTarget = (
      process.env.API_PROXY_TARGET ||
      process.env.NEXT_PUBLIC_API_BASE_URL ||
      "https://rsf-api.agentsofhr.com"
    ).replace(/\/+$/, "");
    return [
      {
        source: "/api/:path*",
        destination: `${proxyTarget}/api/:path*`,
      },
    ];
  },
  webpack: (config, { dev }) => {
    if (dev) {
      // Avoid writing the large incremental Webpack cache to an almost-full disk.
      config.cache = { type: "memory" };
    }
    return config;
  },
});

export default nextConfig;
