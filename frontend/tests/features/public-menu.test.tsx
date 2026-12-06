import { act, fireEvent, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { describePosition } from "@/features/public-menu/navigation";
import { MenuFeed } from "@/features/public-menu/MenuFeed";
import { PublicMenu } from "@/features/public-menu/PublicMenu";
import type { Page, PublicFeedItem, PublicRestaurant, PublicSlide } from "@/types/api";

const restaurant: PublicRestaurant = {
  name: "Mangaba Brunch & Burger",
  slug: "mangaba",
  description: "Dados fictícios de demonstração.",
  logo_url: null,
  primary_color: "#1f4d3a",
  accent_color: "#d4a017",
  currency: "EUR",
  categories: [
    { id: "c1", name: "Brunch" },
    { id: "c2", name: "Burgers" },
  ],
};

const info: PublicSlide = { id: "info", content_type: "product_info", media_url: null, mime_type: null, poster_url: null, alt_text: null, caption: null };
const image = (id: string, alt: string): PublicSlide => ({
  id, content_type: "image", media_url: `http://localhost:9000/menu-media/${id}.webp`, mime_type: "image/webp", poster_url: null, alt_text: alt, caption: null,
});
const video: PublicSlide = {
  id: "v", content_type: "video", media_url: "http://localhost:9000/menu-media/v.mp4", mime_type: "video/mp4",
  poster_url: "http://localhost:9000/menu-media/p.webp", alt_text: "Hambúrguer na tábua", caption: "Vídeo ilustrativo.",
};

function item(id: string, name: string, slides: PublicSlide[], overrides: Partial<PublicFeedItem["product"]> = {}, category = restaurant.categories[0]!): PublicFeedItem {
  return {
    id,
    category,
    slides: slides.map((slide) => ({ ...slide, id: `${id}-${slide.id}` })),
    product: {
      id: `p-${id}`, name, description: `${name} da casa`, ingredients: "ingredientes", allergens: "leite",
      additional_info: null, price: "12.90", is_available: true, ...overrides,
    },
  };
}

const acai = item("a", "Bowl de Açaí", [image("i", "Açaí na cuia"), info]);
const burger = item("b", "Hambúrguer Artesanal", [image("i", "Hambúrguer"), video, info], { is_available: false }, restaurant.categories[1]!);
const pao = item("c", "Pão de Queijo", [image("i", "Pães de queijo"), info]);

function page(items: PublicFeedItem[], total = items.length): Page<PublicFeedItem> {
  return { items, total, offset: 0, limit: 10 };
}

const feed = () => screen.getByRole("region", { name: /Cardápio/ });
const status = () => screen.getByRole("status", { hidden: true }).textContent;

let play: ReturnType<typeof vi.fn>;
let pause: ReturnType<typeof vi.fn>;

beforeEach(() => {
  play = vi.fn(() => Promise.resolve());
  pause = vi.fn();
  Object.defineProperty(HTMLMediaElement.prototype, "play", { configurable: true, value: play });
  Object.defineProperty(HTMLMediaElement.prototype, "pause", { configurable: true, value: pause });
});

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("public menu", () => {
  it("shows the entry screen before the feed", async () => {
    render(<PublicMenu restaurant={restaurant} initialPage={page([acai])} />);
    expect(screen.getByRole("heading", { name: "Descubra novos sabores" })).toBeInTheDocument();
    expect(screen.getByText("Um cardápio diferente")).toBeInTheDocument();
    expect(screen.getByText("Sem cadastro ou instalação")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Explorar cardápio" }));
    expect(feed()).toBeInTheDocument();
  });

  it("navigates with the keyboard, announces the position and stays finite", () => {
    render(<MenuFeed restaurant={restaurant} initialPage={page([acai, burger, pao])} />);
    expect(status()).toBe("Bowl de Açaí. Produto 1 de 3. Tela 1 de 2.");

    fireEvent.keyDown(feed(), { key: "ArrowUp" }); // no wrap-around at the start
    expect(status()).toContain("Produto 1 de 3");

    fireEvent.keyDown(feed(), { key: "ArrowDown" });
    expect(status()).toBe("Hambúrguer Artesanal. Produto 2 de 3. Tela 1 de 3. Produto temporariamente indisponível.");

    fireEvent.keyDown(feed(), { key: "ArrowRight" });
    expect(status()).toContain("Tela 2 de 3");

    fireEvent.keyDown(feed(), { key: "PageDown" }); // changing product resets to the first slide
    expect(status()).toBe("Pão de Queijo. Produto 3 de 3. Tela 1 de 2.");

    fireEvent.keyDown(feed(), { key: "End" });
    expect(status()).toBe("Fim do cardápio.");
    expect(screen.getByRole("button", { name: "Próximo produto" })).toBeDisabled();

    fireEvent.keyDown(feed(), { key: "Home" });
    expect(status()).toContain("Bowl de Açaí");
  });

  it("offers buttons for every gesture", async () => {
    render(<MenuFeed restaurant={restaurant} initialPage={page([acai, burger])} />);
    expect(screen.getByRole("button", { name: "Produto anterior" })).toBeDisabled();
    expect(screen.getByRole("button", { name: "Tela anterior" })).toBeDisabled();

    await userEvent.click(screen.getByRole("button", { name: "Próxima tela" }));
    expect(status()).toContain("Tela 2 de 2");

    await userEvent.click(screen.getByRole("button", { name: "Próximo produto" }));
    expect(status()).toContain("Hambúrguer Artesanal. Produto 2 de 2. Tela 1 de 3");

    await userEvent.click(screen.getByRole("button", { name: "Ver informações do produto" }));
    expect(status()).toContain("Tela 3 de 3");
  });

  it("keeps unavailable products visible with a textual alert", () => {
    render(<MenuFeed restaurant={restaurant} initialPage={page([burger])} />);
    const article = screen.getByRole("article", { name: /Hambúrguer Artesanal/ });
    expect(within(article).getByRole("note")).toHaveTextContent("Produto temporariamente indisponível");
    expect(within(article).getAllByText("Preço: 12,90 euros").length).toBeGreaterThan(0);
  });

  it("plays only the visible video, muted, with play and sound controls", async () => {
    render(<MenuFeed restaurant={restaurant} initialPage={page([burger])} />);
    expect(screen.queryByRole("button", { name: "Ativar som" })).not.toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: "Próxima tela" }));
    const videoElement = document.querySelector("video")!;
    expect(play).toHaveBeenCalled();
    expect(videoElement.muted).toBe(true);

    fireEvent.play(videoElement);
    await userEvent.click(screen.getByRole("button", { name: "Pausar vídeo" }));
    expect(pause).toHaveBeenCalled();

    await userEvent.click(screen.getByRole("button", { name: "Ativar som" }));
    expect(videoElement.muted).toBe(false);
    expect(screen.getByRole("button", { name: "Desativar som" })).toBeInTheDocument();
  });

  it("does not autoplay when the visitor prefers reduced motion", async () => {
    vi.stubGlobal("matchMedia", (query: string) => ({ matches: query.includes("reduce"), addEventListener: () => {}, removeEventListener: () => {} }));
    render(<MenuFeed restaurant={restaurant} initialPage={page([burger])} />);
    await userEvent.click(screen.getByRole("button", { name: "Próxima tela" }));
    expect(play).not.toHaveBeenCalled();
    expect(screen.getByRole("button", { name: "Reproduzir vídeo" })).toBeInTheDocument();
  });

  it("filters by category through the public API", async () => {
    const fetchMock = vi.fn(async () => new Response(JSON.stringify(page([burger])), { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);
    render(<MenuFeed restaurant={restaurant} initialPage={page([acai, burger])} />);

    await userEvent.click(screen.getByRole("button", { name: "Burgers" }));
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/v1/public/restaurants/mangaba/feed?offset=0&limit=10&category_id=c2",
      expect.objectContaining({ method: "GET" }),
    );
    expect(screen.getByRole("button", { name: "Burgers" })).toHaveAttribute("aria-pressed", "true");
    expect(status()).toBe(
      "Mostrando Burgers: 1 produto. Hambúrguer Artesanal. Produto 1 de 1. Tela 1 de 3. Produto temporariamente indisponível.",
    );
    expect(screen.queryByRole("article", { name: /Bowl de Açaí/ })).not.toBeInTheDocument();
  });

  it("loads the next page when approaching the end", async () => {
    const fetchMock = vi.fn(async () => new Response(JSON.stringify({ ...page([pao], 3), offset: 2 }), { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);
    await act(async () => {
      render(<MenuFeed restaurant={restaurant} initialPage={page([acai, burger], 3)} />);
    });
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/v1/public/restaurants/mangaba/feed?offset=2&limit=10",
      expect.anything(),
    );
    expect(await screen.findByRole("article", { name: /Pão de Queijo, produto 3 de 3/ })).toBeInTheDocument();
  });

  it("describes the end of the feed", () => {
    expect(describePosition(undefined, 3, 3, 0)).toBe("Fim do cardápio.");
  });
});
