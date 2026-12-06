import type { Metadata, Viewport } from "next";
import { headers } from "next/headers";

import "./globals.css";

export const metadata: Metadata = {
  title: {
    default: "Cardápio Digital Interativo",
    template: "%s · Cardápio Digital Interativo",
  },
  description: "Cardápios digitais audiovisuais e interativos para restaurantes e cafés.",
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  viewportFit: "cover",
};

export default async function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  // Reading request headers opts every page into dynamic rendering, which lets
  // Next.js attach the per-request CSP nonce (set in middleware) to its scripts.
  await headers();
  return (
    <html lang="pt-BR">
      <body className="min-h-dvh antialiased">{children}</body>
    </html>
  );
}
