import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { SlideRenderer } from "@/features/menu/SlideRenderer";
import { PublicationStatus } from "@/features/publications/PublicationStatus";

import { imageSlide, publication, slide } from "../fixtures";

const product = publication().product;

describe("SlideRenderer", () => {
  it("renders product info with price, allergens and a textual unavailability warning", () => {
    render(<SlideRenderer slide={slide()} product={product} currency="EUR" />);
    expect(screen.getByRole("heading", { name: "Hambúrguer Artesanal" })).toBeInTheDocument();
    expect(screen.getByText("Preço: 12,90 euros")).toBeInTheDocument();
    expect(screen.getByText("trigo, leite e ovos")).toBeInTheDocument();
    expect(screen.getByRole("note")).toHaveTextContent("Produto temporariamente indisponível");
  });

  it("omits the warning for available products", () => {
    render(<SlideRenderer slide={slide()} product={{ ...product, is_available: true }} currency="EUR" />);
    expect(screen.queryByRole("note")).not.toBeInTheDocument();
  });

  it("renders images with alt text and lazy loading unless prioritized", () => {
    const { rerender } = render(<SlideRenderer slide={imageSlide} product={product} currency="EUR" />);
    const img = screen.getByRole("img", { name: "Hambúrguer no prato" });
    expect(img).toHaveAttribute("loading", "lazy");
    rerender(<SlideRenderer slide={imageSlide} product={product} currency="EUR" priority />);
    expect(screen.getByRole("img")).toHaveAttribute("loading", "eager");
  });

  it("renders videos muted, with controls, poster and no preload by default", () => {
    const video = slide({ content_type: "video", media_url: "v.mp4", mime_type: "video/mp4", poster_url: "p.webp", alt_text: "Preparo" });
    const { container } = render(<SlideRenderer slide={video} product={product} currency="EUR" />);
    const element = container.querySelector("video")!;
    expect(element).toHaveAttribute("poster", "p.webp");
    expect(element).toHaveAttribute("preload", "none");
    expect(element).toHaveAttribute("aria-label", "Preparo");
    expect(element.muted).toBe(true);
    expect(element.controls).toBe(true);
  });

  it("renders text slides", () => {
    render(<SlideRenderer slide={slide({ content_type: "text", caption: "Feito na hora" })} product={product} currency="EUR" />);
    expect(screen.getByText("Feito na hora")).toBeInTheDocument();
  });
});

describe("PublicationStatus", () => {
  it("explains visibility in text", () => {
    const { rerender } = render(<PublicationStatus publication={publication()} />);
    expect(screen.getByText("Inativa")).toBeInTheDocument();
    rerender(<PublicationStatus publication={publication({ is_active: true, is_public: true })} />);
    expect(screen.getByText("Visível no cardápio")).toBeInTheDocument();
    rerender(
      <PublicationStatus
        publication={publication({ is_active: true, is_public: false, product: { ...product, category_active: false } })}
      />,
    );
    expect(screen.getByText("Ativa, oculta: categoria inativa")).toBeInTheDocument();
  });
});
