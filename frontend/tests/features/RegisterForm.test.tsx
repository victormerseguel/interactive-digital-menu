import "../mocks/navigation";

import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";

import { RegisterForm } from "@/features/auth/RegisterForm";

describe("RegisterForm", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("suggests the public address from the restaurant name", async () => {
    render(<RegisterForm />);
    await userEvent.type(screen.getByLabelText(/Nome do estabelecimento/), "Café Central");
    expect(screen.getByLabelText(/Endereço do cardápio/)).toHaveValue("cafe-central");
    expect(screen.getByText("/m/cafe-central")).toBeInTheDocument();
  });

  it("maps API conflicts to the corresponding field", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(
          JSON.stringify({ error: { code: "slug_taken", message: "Este endereço já está em uso. Escolha outro.", details: [] } }),
          { status: 409 },
        ),
      ),
    );
    render(<RegisterForm />);
    await userEvent.type(screen.getByLabelText(/Nome do estabelecimento/), "Mangaba");
    await userEvent.type(screen.getByLabelText(/Seu nome/), "Ana");
    await userEvent.type(screen.getByLabelText(/^Email/), "ana@example.com");
    await userEvent.type(screen.getByLabelText(/^Senha/), "uma-senha-bem-segura");
    await userEvent.type(screen.getByLabelText(/Confirme a senha/), "uma-senha-bem-segura");
    await userEvent.click(screen.getByRole("button", { name: "Cadastrar estabelecimento" }));

    expect(await screen.findByText("Este endereço já está em uso. Escolha outro.")).toBeInTheDocument();
    expect(screen.getByLabelText(/Endereço do cardápio/)).toHaveAttribute("aria-invalid", "true");
  });
});
