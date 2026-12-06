import { describe, expect, it } from "vitest";

import { contrastRatio, isHexColor, readableTextColor } from "@/lib/color";
import { brandThemeStyle } from "@/lib/theme";

describe("contrastRatio", () => {
  it("returns 21 for black on white", () => {
    expect(contrastRatio("#000000", "#ffffff")).toBeCloseTo(21, 1);
  });

  it("is symmetric", () => {
    expect(contrastRatio("#1f4d3a", "#f5ecd7")).toBeCloseTo(contrastRatio("#f5ecd7", "#1f4d3a"), 6);
  });
});

describe("readableTextColor", () => {
  it("uses white text on dark green", () => {
    expect(readableTextColor("#1f4d3a")).toBe("#ffffff");
  });

  it("uses dark text on cream and amber", () => {
    expect(readableTextColor("#f5ecd7")).toBe("#000000");
    expect(readableTextColor("#d4a017")).toBe("#000000");
  });

  it("always reaches at least 4.5:1 for typical brand colors", () => {
    for (const color of ["#1f4d3a", "#d4a017", "#e11d48", "#2563eb", "#777777", "#757575", "#808080"]) {
      expect(contrastRatio(color, readableTextColor(color))).toBeGreaterThanOrEqual(4.5);
    }
  });
});

describe("brandThemeStyle", () => {
  it("falls back to platform defaults for invalid colors", () => {
    const style = brandThemeStyle({ primaryColor: "red", accentColor: null }) as Record<string, string>;
    expect(style["--brand-primary"]).toBe("#1f2937");
    expect(isHexColor(style["--brand-accent"] ?? "")).toBe(true);
  });

  it("exposes the restaurant colors and readable foregrounds", () => {
    const style = brandThemeStyle({ primaryColor: "#1f4d3a", accentColor: "#d4a017" }) as Record<string, string>;
    expect(style["--brand-primary"]).toBe("#1f4d3a");
    expect(style["--brand-on-primary"]).toBe("#ffffff");
    expect(style["--brand-on-accent"]).toBe("#000000");
  });
});
