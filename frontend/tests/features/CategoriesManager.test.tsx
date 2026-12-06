import "../mocks/navigation";

import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";

import { CategoriesManager } from "@/features/categories/CategoriesManager";

import { json, renderWithSession } from "../utils";

const categories = [
  { id: "c1", name: "Brunch", description: null, display_order: 0, is_active: true, created_at: "", updated_at: "" },
  { id: "c2", name: "Bebidas", description: "Sucos", display_order: 1, is_active: false, created_at: "", updated_at: "" },
];

describe("CategoriesManager", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("shows a loading state and then the ordered list with textual status", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(json(200, categories)));
    renderWithSession(<CategoriesManager />);
    expect(screen.getByText("Carregando…")).toBeInTheDocument();
    const items = await screen.findAllByRole("listitem");
    expect(items).toHaveLength(2);
    expect(within(items[1]!).getByText("Inativa")).toBeInTheDocument();
  });

  it("disables moving the first item up and the last item down", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(json(200, categories)));
    renderWithSession(<CategoriesManager />);
    expect(await screen.findByRole("button", { name: "Mover Brunch para cima" })).toBeDisabled();
    expect(screen.getByRole("button", { name: "Mover Bebidas para baixo" })).toBeDisabled();
    expect(screen.getByRole("button", { name: "Mover Brunch para baixo" })).toBeEnabled();
  });

  it("sends the full new order when moving an item", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(json(200, categories))
      .mockResolvedValueOnce(json(200, [categories[1], categories[0]]));
    vi.stubGlobal("fetch", fetchMock);
    renderWithSession(<CategoriesManager />);
    await userEvent.click(await screen.findByRole("button", { name: "Mover Bebidas para cima" }));
    expect(fetchMock).toHaveBeenLastCalledWith(
      "/api/v1/categories/order",
      expect.objectContaining({ method: "PUT", body: JSON.stringify({ ids: ["c2", "c1"] }) }),
    );
    expect(await screen.findByText(/Bebidas movida para a posição 1 de 2/)).toBeInTheDocument();
  });

  it("shows an empty state", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(json(200, [])));
    renderWithSession(<CategoriesManager />);
    expect(await screen.findByText("Nenhuma categoria cadastrada")).toBeInTheDocument();
  });

  it("shows an error state with retry", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(json(500, { error: { code: "internal_error", message: "Falha no servidor", details: [] } })));
    renderWithSession(<CategoriesManager />);
    expect(await screen.findByRole("alert")).toHaveTextContent("Falha no servidor");
    expect(screen.getByRole("button", { name: "Tentar novamente" })).toBeInTheDocument();
  });

  it("is read-only for editors", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(json(200, categories)));
    renderWithSession(<CategoriesManager />, "editor");
    await screen.findAllByRole("listitem");
    expect(screen.queryByRole("button", { name: /Mover/ })).not.toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: "Nova categoria" })).not.toBeInTheDocument();
    expect(screen.getByText("Somente leitura")).toBeInTheDocument();
  });

  it("validates the name before creating", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(json(200, [])));
    renderWithSession(<CategoriesManager />);
    await userEvent.click(await screen.findByRole("button", { name: "Criar categoria" }));
    expect(screen.getByText("Informe o nome da categoria.")).toBeInTheDocument();
  });
});
