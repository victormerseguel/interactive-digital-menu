import { describe, expect, it } from "vitest";

import { formatPrice, formatPriceForSpeech, normalizePriceInput } from "@/lib/format";

const nbsp = / /g;

describe("formatPrice", () => {
  it("formats euro prices with comma decimal separator", () => {
    expect(formatPrice("12.90", "EUR").replace(nbsp, " ")).toBe("€ 12,90");
  });

  it("formats zero and integer values with two decimals", () => {
    expect(formatPrice("0", "EUR").replace(nbsp, " ")).toBe("€ 0,00");
    expect(formatPrice(5, "BRL").replace(nbsp, " ")).toBe("R$ 5,00");
  });

  it("uses thousands separator", () => {
    expect(formatPrice("1234.5", "EUR").replace(nbsp, " ")).toBe("€ 1.234,50");
  });

  it("returns empty string for invalid amounts", () => {
    expect(formatPrice("abc", "EUR")).toBe("");
  });
});

describe("formatPriceForSpeech", () => {
  it("spells the currency name", () => {
    expect(formatPriceForSpeech("12.90", "EUR")).toBe("12,90 euros");
    expect(formatPriceForSpeech("1.00", "EUR")).toBe("1,00 euro");
  });

  it("falls back to the currency code", () => {
    expect(formatPriceForSpeech("3.5", "GBP")).toBe("3,50 GBP");
  });
});

describe("normalizePriceInput", () => {
  it.each([
    ["12,9", "12.90"],
    ["12.90", "12.90"],
    [" 7 ", "7.00"],
    ["0,05", "0.05"],
    ["007,5", "7.50"],
  ])("normalizes %s to %s", (input, expected) => {
    expect(normalizePriceInput(input)).toBe(expected);
  });

  it.each(["", "-1", "1,234", "abc", "12.", "123456789"])("rejects %s", (input) => {
    expect(normalizePriceInput(input)).toBeNull();
  });
});
