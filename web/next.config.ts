import type { NextConfig } from "next";
// import createMDX from '@next/mdx';
import createNextIntlPlugin from 'next-intl/plugin';
const withNextIntl = createNextIntlPlugin();
const nextConfig: NextConfig = {
  // pageExtensions: ['js', 'jsx', 'md', 'mdx', 'ts', 'tsx'],
  // output: 'export',
  distDir: './dist',
  // 防止dev模式下模拟立即卸载组件和重新挂载组件的行为
  reactStrictMode: false,
  // 开发模式下代理 API 请求到后端，避免 CORS 问题
  async rewrites() {
    return [
      {
        source: '/adh/:path*',
        destination: `http://localhost:8880/adh/:path*`,
      },
    ];
  },
};

// const withMDX = createMDX({
//   // Add markdown plugins here, as desired
// })

// export default withMDX(withNextIntl(nextConfig));
export default withNextIntl(nextConfig);
