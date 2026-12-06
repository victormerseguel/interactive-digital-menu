import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";

import { AvailabilityToggle } from "@/features/products/AvailabilityToggle";
import type { Product } from "@/types/api";

import { json } from "../utils";

const product: Product = {
  id: "p1", category_id: "c1", category: null, name: "Hambúrguer Artesanal", description: "d", ingredients: "i",
  allergens: "a", additional_info: null, price: "12.90", is_available: true, is_active: true,
  created_at: "", updated_at: "",
};

describe("AvailabilityToggle", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("exposes switch semantics with a textual state", () => {
    render(<AvailabilityToggle product={product} onChange={vi.fn()} onError={vi.fn()} />);
    const toggle = screen.getByRole("switch", { name: "Disponibilidade de Hambúrguer Artesanal" });
    expect(toggle).toHaveAttribute("aria-checked", "true");
    expect(toggle).toHaveTextContent("Disponível");
  });

  it("shows the unavailable state in text", () => {
    render(<AvailabilityToggle product={{ ...product, is_available: false }} onChange={vi.fn()} onError={vi.fn()} />);
    expect(screen.getByRole("switch")).toHaveTextContent("Indisponível");
    expect(screen.getByRole("switch")).toHaveAttribute("aria-checked", "false");
  });

  it("calls the availability endpoint and reports the updated product", async () => {
    const fetchMock = vi.fn().mockResolvedValue(json(200, { ...product, is_available: false }));
    vi.stubGlobal("fetch", fetchMock);
    const onChange = vi.fn();
    render(<AvailabilityToggle product={product} onChange={onChange} onError={vi.fn()} />);
    await userEvent.click(screen.getByRole("switch"));
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/v1/products/p1/availability",
      expect.objectContaining({ method: "PATCH", body: JSON.stringify({ is_available: false }) }),
    );
    expect(onChange).toHaveBeenCalledWith(expect.objectContaining({ is_available: false }));
  });

  it("reports API errors", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(json(403, { error: { code: "permission_denied", message: "Sem permissão", details: [] } })));
    const onError = vi.fn();
    render(<AvailabilityToggle product={product} onChange={vi.fn()} onError={onError} />);
    await userEvent.click(screen.getByRole("switch"));
    expect(onError).toHaveBeenCalledWith("Sem permissão");
  });
});
