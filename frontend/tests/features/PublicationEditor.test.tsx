import "../mocks/navigation";

import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";

import { PublicationEditor } from "@/features/publications/PublicationEditor";

import { imageSlide, publication } from "../fixtures";
import { json, renderWithSession } from "../utils";

describe("PublicationEditor", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("disables activation until an audiovisual slide exists and explains why", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(json(200, publication())));
    renderWithSession(<PublicationEditor publicationId="pub1" />);
    const button = await screen.findByRole("button", { name: "Ativar publicação" });
    expect(button).toBeDisabled();
    expect(button).toHaveAccessibleDescription("Adicione pelo menos uma foto ou vídeo para ativar.");
    expect(screen.getByText("Tela 1 de 1")).toBeInTheDocument();
  });

  it("activates a publication with media", async () => {
    const withMedia = publication({ slides: [publication().slides[0]!, imageSlide] });
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(json(200, withMedia))
      .mockResolvedValueOnce(json(200, { ...withMedia, is_active: true, is_public: true }));
    vi.stubGlobal("fetch", fetchMock);
    renderWithSession(<PublicationEditor publicationId="pub1" />);
    await userEvent.click(await screen.findByRole("button", { name: "Ativar publicação" }));
    expect(fetchMock).toHaveBeenLastCalledWith("/api/v1/publications/pub1/activate", expect.objectContaining({ method: "POST" }));
    expect(await screen.findByText("Visível no cardápio")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Desativar" })).toBeInTheDocument();
  });

  it("hides delete actions from editors", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(json(200, publication({ slides: [imageSlide] }))));
    renderWithSession(<PublicationEditor publicationId="pub1" />, "editor");
    await screen.findByRole("heading", { name: "Hambúrguer Artesanal", level: 1 });
    expect(screen.queryByRole("button", { name: /^Excluir/ })).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Editar Tela 1: Foto/ })).toBeInTheDocument();
  });

  it("validates a new text slide before sending", async () => {
    const fetchMock = vi.fn().mockResolvedValue(json(200, publication()));
    vi.stubGlobal("fetch", fetchMock);
    renderWithSession(<PublicationEditor publicationId="pub1" />);
    await userEvent.selectOptions(await screen.findByLabelText("Tipo de tela"), "text");
    await userEvent.click(screen.getByRole("button", { name: "Adicionar tela" }));
    expect(screen.getByText("Informe o texto desta tela.")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledTimes(1);

    fetchMock.mockResolvedValueOnce(json(201, publication({ slides: [publication().slides[0]!, { ...imageSlide, content_type: "text", caption: "Feito na hora", media_url: null }] })));
    await userEvent.type(screen.getByLabelText(/Texto da tela/), "Feito na hora");
    await userEvent.click(screen.getByRole("button", { name: "Adicionar tela" }));
    expect(fetchMock).toHaveBeenLastCalledWith(
      "/api/v1/publications/pub1/slides",
      expect.objectContaining({ body: JSON.stringify({ content_type: "text", media_id: null, poster_id: null, alt_text: null, caption: "Feito na hora" }) }),
    );
    expect(await screen.findByText("Tela adicionada.")).toBeInTheDocument();
  });
});
