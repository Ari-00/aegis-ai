export default {
  devIndicators: false,
  env: { NEXT_PUBLIC_CLOUD: process.env.AEGIS_CLOUD === "1" ? "1" : "0" },
  experimental: { proxyTimeout: 180000 },
  async rewrites() {
    if (process.env.AEGIS_CLOUD === "1" || process.env.VERCEL === "1") return [];
    return { beforeFiles: [
      {
        source: "/api/:path*",
        destination:
          (process.env.API_URL || "http://127.0.0.1:8000") + "/api/:path*",
      },
    ], afterFiles: [], fallback: [] };
  },
};
