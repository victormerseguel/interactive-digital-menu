import { screen } from "@testing-library/react";
import QRCode from "qrcode";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { QrCodePanel } from "@/features/qr-code/QrCodePanel";
import { buildQrCode, publicMenuUrl } from "@/features/qr-code/qr";

import { renderWithSession } from "../utils";

vi.mock("@/features/qr-code/qr", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/features/qr-code/qr")>();
  return { ...actual, buildQrCode: vi.fn(async () => ({ svg: "<svg></svg>", pngDataUrl: "data:image/png;base64,AAAA" })) };
});

beforeEach(() => {
  URL.createObjectURL = vi.fn(() => "blob:qr-svg");
  URL.revokeObjectURL = vi.fn();
});

describe("QR Code (RF08)", () => {
  it("builds the public menu address from the restaurant slug", () => {
    expect(publicMenuUrl("mangaba", "https://cardapio.example/")).toBe("https://cardapio.example/m/mangaba");
  });

  it("encodes the public address in a scannable SVG", async () => {
    const svg = await QRCode.toString(publicMenuUrl("mangaba", "http://localhost:3000"), { type: "svg", errorCorrectionLevel: "M" });
    expect(svg).toMatch(/^<svg/);
    expect(svg).toContain('stroke="#000000"');
  });

  it("shows the code with PNG and SVG downloads", async () => {
    renderWithSession(<QrCodePanel />, "editor");
    const image = await screen.findByRole("img", { name: "QR Code que abre o cardápio público de Mangaba" });
    expect(image).toHaveAttribute("src", "data:image/png;base64,AAAA");
    expect(buildQrCode).toHaveBeenCalledWith("http://localhost:3000/m/mangaba");
    expect(screen.getByText("http://localhost:3000/m/mangaba")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Baixar PNG" })).toHaveAttribute("download", "cardapio-mangaba.png");
    expect(screen.getByRole("link", { name: "Baixar SVG" })).toHaveAttribute("href", "blob:qr-svg");
    expect(screen.getByRole("link", { name: /Abrir cardápio/ })).toHaveAttribute("href", "http://localhost:3000/m/mangaba");
  });
});
