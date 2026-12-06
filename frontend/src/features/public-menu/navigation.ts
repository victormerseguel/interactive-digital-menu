import type { PublicFeedItem } from "@/types/api";

export function clamp(value: number, min: number, max: number): number {
  return Math.min(Math.max(value, min), max);
}

export function slideLabel(slideIndex: number, slideCount: number): string {
  return `Tela ${slideIndex + 1} de ${slideCount}`;
}

/** Screen-reader announcement for the current position in the feed. */
export function describePosition(
  item: PublicFeedItem | undefined,
  productIndex: number,
  productTotal: number,
  slideIndex: number,
): string {
  if (!item) return "Fim do cardápio.";
  const parts = [
    `${item.product.name}.`,
    `Produto ${productIndex + 1} de ${productTotal}.`,
    `${slideLabel(slideIndex, item.slides.length)}.`,
  ];
  if (!item.product.is_available) parts.push("Produto temporariamente indisponível.");
  return parts.join(" ");
}

/** Index of the product details slide, used by the "Ver informações" shortcut. */
export function infoSlideIndex(item: PublicFeedItem): number {
  return item.slides.findIndex((slide) => slide.content_type === "product_info");
}
