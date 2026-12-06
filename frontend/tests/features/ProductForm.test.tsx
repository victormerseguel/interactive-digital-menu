import "../mocks/navigation";

import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";

import { ProductForm } from "@/features/products/ProductForm";

import { routerMock } from "../mocks/navigation";
import { json, renderWithSession } from "../utils";

const categories = [{ id: "c1", name: "Burgers", description: null, display_order: 0, is_active: true, created_at: "", updated_at: "" }];

async function fill() {
  await userEvent.type(screen.getByLabelText(/^Nome/), "Hambúrguer Artesanal");
  await userEvent.type(screen.getByLabelText(/Descrição curta/), "Brioche e cheddar");
  await userEvent.type(screen.getByLabelText(/^Ingredientes/), "brioche, carne, cheddar, alface e molho da casa");
  await userEvent.type(screen.getByLabelText(/^Alergênicos/), "trigo, leite e ovos");
  await userEvent.type(screen.getByLabelText(/Preço \(EUR\)/), "12,9");
}

describe("ProductForm", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.clearAllMocks();
  });

  it("preselects the only category and sends a normalized decimal price", async () => {
    const fetchMock = vi.fn().mockResolvedValue(json(201, {}));
    vi.stubGlobal("fetch", fetchMock);
    renderWithSession(<ProductForm categories={categories} />);
    expect(screen.getByLabelText(/Categoria/)).toHaveValue("c1");
    await fill();
    await userEvent.click(screen.getByRole("button", { name: "Cadastrar produto" }));

    const body = JSON.parse(fetchMock.mock.calls[0]?.[1]?.body as string);
    expect(body).toMatchObject({ category_id: "c1", price: "12.90", allergens: "trigo, leite e ovos", additional_info: null });
    expect(routerMock.push).toHaveBeenCalledWith("/admin/products");
  });

  it("shows field errors and focuses the first invalid field", async () => {
    vi.stubGlobal("fetch", vi.fn());
    renderWithSession(<ProductForm categories={categories} />);
    await userEvent.click(screen.getByRole("button", { name: "Cadastrar produto" }));
    expect(screen.getByText("Informe o nome do produto.")).toBeInTheDocument();
    expect(screen.getByLabelText(/^Nome/)).toHaveFocus();
    expect(fetch).not.toHaveBeenCalled();
  });

  it("maps API field errors to inputs", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        json(422, { error: { code: "validation_error", message: "Verifique os dados informados.", details: [{ field: "category_id", message: "Categoria não encontrada." }] } }),
      ),
    );
    renderWithSession(<ProductForm categories={categories} />);
    await fill();
    await userEvent.click(screen.getByRole("button", { name: "Cadastrar produto" }));
    expect(await screen.findByText("Categoria não encontrada.")).toBeInTheDocument();
    expect(screen.getByLabelText(/Categoria/)).toHaveAttribute("aria-invalid", "true");
  });
});
