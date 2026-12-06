import type { ContentType, MediaAsset, MediaKind, Page, Publication } from "@/types/api";

import { apiFetch } from "./api";

export const MEDIA_LIMITS: Record<MediaKind, { bytes: number; label: string; types: string[] }> = {
  image: { bytes: 8 * 1024 * 1024, label: "8 MB", types: ["image/jpeg", "image/png", "image/webp"] },
  video: { bytes: 50 * 1024 * 1024, label: "50 MB", types: ["video/mp4", "video/webm"] },
};

export const ACCEPTED_MEDIA = [...MEDIA_LIMITS.image.types, ...MEDIA_LIMITS.video.types].join(",");

/** Client-side pre-check for faster feedback; the server validates the binary signature again. */
export function validateMediaFile(file: File, expected?: MediaKind): string | null {
  const kind: MediaKind | undefined = MEDIA_LIMITS.image.types.includes(file.type)
    ? "image"
    : MEDIA_LIMITS.video.types.includes(file.type)
      ? "video"
      : undefined;
  if (!kind) return "Formato não suportado. Envie imagens JPEG, PNG ou WebP, ou vídeos MP4 ou WebM.";
  if (expected && kind !== expected) return expected === "image" ? "Selecione uma imagem." : "Selecione um vídeo.";
  if (file.size > MEDIA_LIMITS[kind].bytes) return `O arquivo excede o limite de ${MEDIA_LIMITS[kind].label}.`;
  return null;
}

export const mediaService = {
  list: (offset = 0, limit = 50) => apiFetch<Page<MediaAsset>>(`/media?offset=${offset}&limit=${limit}`),
  upload: (file: File) => {
    const form = new FormData();
    form.append("file", file);
    return apiFetch<MediaAsset>("/media", { method: "POST", body: form });
  },
  remove: (id: string) => apiFetch<void>(`/media/${id}`, { method: "DELETE" }),
};

export interface SlideInput {
  content_type: ContentType;
  media_id?: string | null;
  poster_id?: string | null;
  alt_text?: string | null;
  caption?: string | null;
}

export const publicationsService = {
  list: () => apiFetch<Publication[]>("/publications"),
  get: (id: string) => apiFetch<Publication>(`/publications/${id}`),
  create: (productId: string) => apiFetch<Publication>("/publications", { method: "POST", body: { product_id: productId } }),
  remove: (id: string) => apiFetch<void>(`/publications/${id}`, { method: "DELETE" }),
  reorder: (ids: string[]) => apiFetch<void>("/publications/order", { method: "PUT", body: { ids } }),
  setActive: (id: string, active: boolean) =>
    apiFetch<Publication>(`/publications/${id}/${active ? "activate" : "deactivate"}`, { method: "POST" }),
  addSlide: (id: string, input: SlideInput) =>
    apiFetch<Publication>(`/publications/${id}/slides`, { method: "POST", body: input }),
  updateSlide: (id: string, slideId: string, changes: Omit<SlideInput, "content_type">) =>
    apiFetch<Publication>(`/publications/${id}/slides/${slideId}`, { method: "PATCH", body: changes }),
  removeSlide: (id: string, slideId: string) =>
    apiFetch<Publication>(`/publications/${id}/slides/${slideId}`, { method: "DELETE" }),
  reorderSlides: (id: string, ids: string[]) =>
    apiFetch<Publication>(`/publications/${id}/slides/order`, { method: "PUT", body: { ids } }),
};

export const CONTENT_TYPE_LABELS: Record<ContentType, string> = {
  image: "Foto",
  video: "Vídeo",
  text: "Texto",
  product_info: "Informações do produto",
};
