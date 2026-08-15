/** @type {import('next').NextConfig} */
const backend = process.env.NEXT_PUBLIC_BACKEND_BASE_URL || "http://localhost:8001";

const nextConfig = {
  async rewrites() {
    return [
      { source: "/api/:path*", destination: `${backend}/api/:path*` },
    ];
  },
};

export default nextConfig;
