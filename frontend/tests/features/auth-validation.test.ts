import { describe, expect, it } from "vitest";

import { validateLogin, validateRegister, validateSlug } from "@/features/auth/validation";
import { slugify } from "@/lib/slug";

const valid = {
  restaurantName: "Mangaba Brunch & Burger",
  slug: "mangaba",
  ownerName: "Ana",
  email: "ana@example.com",
  password: "uma-senha-bem-segura",
  passwordConfirmation: "uma-senha-bem-segura",
};

describe("validateRegister", () => {
  it("accepts valid values", () => {
    expect(validateRegister(valid)).toEqual({});
  });

  it("requires a 12 character password", () => {
    expect(validateRegister({ ...valid, password: "curta123", passwordConfirmation: "curta123" }).password).toMatch(
      /12 caracteres/,
    );
  });

  it("requires matching confirmation", () => {
    expect(validateRegister({ ...valid, passwordConfirmation: "outra-senha-qualquer" }).passwordConfirmation).toBe(
      "As senhas não coincidem.",
    );
  });

  it("validates email and required names", () => {
    const errors = validateRegister({ ...valid, email: "invalido", ownerName: " ", restaurantName: "" });
    expect(Object.keys(errors).sort()).toEqual(["email", "ownerName", "restaurantName"]);
  });
});

describe("validateSlug", () => {
  it.each(["ab", "Com Espaco", "-inicio", "admin"])("rejects %s", (slug) => {
    expect(validateSlug(slug)).toBeDefined();
  });

  it("accepts lowercase words with hyphens", () => {
    expect(validateSlug("cafe-central-2")).toBeUndefined();
  });
});

describe("slugify", () => {
  it("removes accents and symbols", () => {
    expect(slugify("Café Central & Pastelaria")).toBe("cafe-central-e-pastelaria");
    expect(slugify("  Mangaba Brunch & Burger ")).toBe("mangaba-brunch-e-burger");
  });
});

describe("validateLogin", () => {
  it("requires email and password", () => {
    expect(validateLogin({ email: "", password: "" })).toEqual({
      email: "Informe o email.",
      password: "Informe a senha.",
    });
  });
});
