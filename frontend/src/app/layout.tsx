import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "TeyMer · 天冥",
  description: "天冥 TeyMer — 一个会思考、会执行的智能体",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh-CN">
      <body>{children}</body>
    </html>
  );
}
