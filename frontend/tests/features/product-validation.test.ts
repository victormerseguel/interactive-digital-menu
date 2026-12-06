import { describe, expect, it } from "vitest";

import { validateProduct, type ProductFormValues } from "@/features/products/validation";
import { move } from "@/services/catalog";

const valid: ProductFormValues = {
  categoryId: "c1",
  name: "Hambúrguer Artesanal",
  description: "Brioche e cheddar",
  ingredients: "brioche, carne, cheddar, alface e molho da casa",
  allergens: "trigo, leite e ovos",
  additionalInfo: "",
  price: "12,90",
  isAvailable: true,
  isActive: true,
};

describe("validateProduct", () => {
  it("accepts a complete product", () => {
    expect(validateProduct(valid)).toEqual({});
  });

  it("requires allergens to be declared explicitly", () => {
    expect(validateProduct({ ...valid, allergens: " " }).allergens).toMatch(/Sem alergênicos declarados/);
  });

  it.each(["-1", "12,999", "abc", ""])("rejects price %s", (price) => {
    expect(validateProduct({ ...valid, price }).price).toBeDefined();
  });

  it("requires a category", () => {
    expect(validateProduct({ ...valid, categoryId: "" }).categoryId).toBe("Selecione a categoria.");
  });

  it("enforces maximum lengths", () => {
    expect(validateProduct({ ...valid, name: "x".repeat(121) }).name).toMatch(/120/);
  });
});

describe("move", () => {
  it("moves items and respects bounds", () => {
    expect(move(["a", "b", "c"], 2, -1)).toEqual(["a", "c", "b"]);
    expect(move(["a", "b", "c"], 0, 1)).toEqual(["b", "a", "c"]);
    const original = ["a", "b"];
    expect(move(original, 0, -1)).toBe(original);
    expect(move(original, 1, 1)).toBe(original);
  });
});
