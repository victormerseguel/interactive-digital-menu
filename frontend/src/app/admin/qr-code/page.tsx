import type { Metadata } from "next";

import { QrCodePanel } from "@/features/qr-code/QrCodePanel";

export const metadata: Metadata = { title: "QR Code" };

export default function QrCodePage() {
  return <QrCodePanel />;
}
