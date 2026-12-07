import type { NextConfig } from "next";
import createNextIntlPlugin from "next-intl/plugin";

const withNextIntl = createNextIntlPlugin();

const nextConfig: NextConfig = {
  output: "standalone",
  // Allow the dev server to be opened through GitHub Codespaces URLs
  allowedDevOrigins: ["*.app.github.dev"],
};

export default withNextIntl(nextConfig);
