"use client";

import { useState } from "react";

import { cn } from "@/lib/cn";
import { ApiError } from "@/services/api";
import { productsService } from "@/services/catalog";
import type { Product } from "@/types/api";

interface AvailabilityToggleProps {
  product: Product;
  onChange: (product: Product) => void;
  onError: (message: string) => void;
}

/** RF06: switch with visible text state ("Disponível" / "Indisponível"), not color only. */
export function AvailabilityToggle({ product, onChange, onError }: AvailabilityToggleProps) {
  const [busy, setBusy] = useState(false);

  async function toggle() {
    if (busy) return;
    setBusy(true);
    try {
      onChange(await productsService.setAvailability(product.id, !product.is_available));
    } catch (err) {
      onError(err instanceof ApiError ? err.message : "Não foi possível alterar a disponibilidade.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <button
      type="button"
      role="switch"
      aria-checked={product.is_available}
      aria-label={`Disponibilidade de ${product.name}`}
      aria-busy={busy || undefined}
      disabled={busy}
      onClick={() => void toggle()}
      className="inline-flex min-h-11 items-center gap-2 rounded-lg px-2 font-medium hover:bg-surface-muted disabled:opacity-60"
    >
      <span
        aria-hidden="true"
        className={cn(
          "relative inline-block h-6 w-11 rounded-full border-2 transition-colors",
          product.is_available ? "border-success bg-success" : "border-ink-muted bg-surface-muted",
        )}
      >
        <span
          className={cn(
            "absolute top-0.5 size-4 rounded-full bg-white shadow transition-transform",
            product.is_available ? "translate-x-5" : "translate-x-0.5 bg-ink-muted",
          )}
        />
      </span>
      <span className={product.is_available ? "text-success" : "text-warning"}>
        {product.is_available ? "Disponível" : "Indisponível"}
      </span>
    </button>
  );
}
