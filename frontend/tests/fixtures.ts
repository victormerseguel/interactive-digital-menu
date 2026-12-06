import type { Publication, Slide } from "@/types/api";

export function slide(overrides: Partial<Slide> = {}): Slide {
  return {
    id: "s1", content_type: "product_info", media_id: null, media_url: null, mime_type: null, poster_id: null,
    poster_url: null, alt_text: null, caption: null, display_order: 0, ...overrides,
  };
}

export function publication(overrides: Partial<Publication> = {}): Publication {
  return {
    id: "pub1",
    product: {
      id: "p1", name: "Hambúrguer Artesanal", description: "Brioche e cheddar",
      ingredients: "brioche, carne, cheddar, alface e molho da casa", allergens: "trigo, leite e ovos",
      additional_info: null, price: "12.90", is_available: false, is_active: true, category_id: "c1",
      category_name: "Burgers", category_active: true,
    },
    display_order: 0, is_active: false, is_public: false, slides: [slide()], created_at: "", updated_at: "",
    ...overrides,
  };
}

export const imageSlide = slide({
  id: "s2", content_type: "image", media_id: "m1", media_url: "http://localhost:9000/menu-media/a.webp",
  mime_type: "image/webp", alt_text: "Hambúrguer no prato", display_order: 1,
});
