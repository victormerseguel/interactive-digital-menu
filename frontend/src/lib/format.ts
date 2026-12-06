const formatters = new Map<string, Intl.NumberFormat>();

function getFormatter(currency: string): Intl.NumberFormat {
  const key = currency.toUpperCase();
  let formatter = formatters.get(key);
  if (!formatter) {
    formatter = new Intl.NumberFormat("pt-BR", {
      style: "currency",
      currency: key,
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });
    formatters.set(key, formatter);
  }
  return formatter;
}

/**
 * Formats a decimal string received from the API (e.g. "12.90").
 * Prices travel as strings to avoid binary floating point in the contract;
 * conversion to Number happens only for display.
 */
export function formatPrice(amount: string | number, currency: string): string {
  const value = typeof amount === "number" ? amount : Number.parseFloat(amount);
  if (!Number.isFinite(value)) {
    return "";
  }
  // Intl inserts a non-breaking space between symbol and value.
  return getFormatter(currency).format(value);
}

const currencyNames: Record<string, [string, string]> = {
  EUR: ["euro", "euros"],
  BRL: ["real", "reais"],
  USD: ["dólar", "dólares"],
};

/** Spoken form for screen readers, e.g. "12,90 euros". */
export function formatPriceForSpeech(amount: string | number, currency: string): string {
  const value = typeof amount === "number" ? amount : Number.parseFloat(amount);
  if (!Number.isFinite(value)) {
    return "";
  }
  const names = currencyNames[currency.toUpperCase()];
  const number = new Intl.NumberFormat("pt-BR", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(value);
  if (!names) {
    return `${number} ${currency.toUpperCase()}`;
  }
  return `${number} ${value === 1 ? names[0] : names[1]}`;
}

/** Normalizes user input like "12,9" or "12.90" to the API decimal format "12.90". */
export function normalizePriceInput(input: string): string | null {
  const cleaned = input.trim().replace(/\s/g, "").replace(",", ".");
  if (!/^\d{1,8}(\.\d{1,2})?$/.test(cleaned)) {
    return null;
  }
  const [integer, fraction = ""] = cleaned.split(".");
  return `${Number.parseInt(integer ?? "0", 10)}.${fraction.padEnd(2, "0")}`;
}
