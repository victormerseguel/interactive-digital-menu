import QRCode from "qrcode";

/** Public address of a restaurant's menu, on the origin the visitor is using (or a configured one). */
export function publicMenuUrl(slug: string, origin: string): string {
  return `${origin.replace(/\/+$/, "")}/m/${encodeURIComponent(slug)}`;
}

const OPTIONS = { errorCorrectionLevel: "M", margin: 2, color: { dark: "#000000", light: "#ffffff" } } as const;

export interface QrCodeFiles {
  svg: string;
  pngDataUrl: string;
}

/** SVG (vector, for print) and a 1024 px PNG, both black on white for maximum scanning contrast. */
export async function buildQrCode(url: string): Promise<QrCodeFiles> {
  const [svg, pngDataUrl] = await Promise.all([
    QRCode.toString(url, { ...OPTIONS, type: "svg" }),
    QRCode.toDataURL(url, { ...OPTIONS, width: 1024 }),
  ]);
  return { svg, pngDataUrl };
}
