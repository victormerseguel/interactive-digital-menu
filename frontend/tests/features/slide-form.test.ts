import { describe, expect, it } from "vitest";

import { slideToValues, validateSlide, valuesToChanges, valuesToInput, type SlideFormValues } from "@/features/publications/SlideForm";
import { validateMediaFile } from "@/services/publications";

import { imageSlide } from "../fixtures";

const base: SlideFormValues = { contentType: "image", media: null, poster: null, altText: "", caption: "" };

describe("validateSlide", () => {
  it("requires media and alt text for audiovisual slides", () => {
    expect(validateSlide(base)).toEqual({
      media_id: "Selecione uma imagem.",
      alt_text: expect.stringMatching(/texto alternativo/),
    });
    expect(validateSlide({ ...base, contentType: "video" }).media_id).toBe("Selecione um vídeo.");
  });

  it("requires text for text slides and nothing for product info", () => {
    expect(validateSlide({ ...base, contentType: "text" })).toEqual({ caption: "Informe o texto desta tela." });
    expect(validateSlide({ ...base, contentType: "product_info" })).toEqual({});
  });

  it("enforces maximum lengths", () => {
    const media = { id: "m", url: "u", kind: "image" as const };
    expect(validateSlide({ ...base, media, altText: "x".repeat(301) }).alt_text).toMatch(/300/);
  });
});

describe("valuesToInput", () => {
  it("drops media fields that do not apply to the slide type", () => {
    const media = { id: "m1", url: "u", kind: "image" as const };
    expect(valuesToInput({ ...base, contentType: "text", media, altText: "x", caption: " Olá " })).toEqual({
      content_type: "text", media_id: null, poster_id: null, alt_text: null, caption: "Olá",
    });
    expect(valuesToInput({ ...base, media, poster: media, altText: " Foto " })).toMatchObject({
      media_id: "m1", poster_id: null, alt_text: "Foto", caption: null,
    });
  });

  it("round-trips an existing slide into changes without the content type", () => {
    const changes = valuesToChanges(slideToValues(imageSlide));
    expect(changes).toEqual({ media_id: "m1", poster_id: null, alt_text: "Hambúrguer no prato", caption: null });
  });
});

describe("validateMediaFile", () => {
  const file = (type: string, size: number) => new File([new Uint8Array(size)], "f", { type });

  it("accepts supported formats within limits", () => {
    expect(validateMediaFile(file("image/png", 10))).toBeNull();
    expect(validateMediaFile(file("video/mp4", 10), "video")).toBeNull();
  });

  it("rejects SVG, wrong kind and oversized files", () => {
    expect(validateMediaFile(file("image/svg+xml", 10))).toMatch(/Formato não suportado/);
    expect(validateMediaFile(file("video/mp4", 10), "image")).toBe("Selecione uma imagem.");
    expect(validateMediaFile(file("image/jpeg", 8 * 1024 * 1024 + 1))).toMatch(/8 MB/);
  });
});
