import type { Page, PublicFeedItem } from "@/types/api";

import { apiFetch } from "./api";

export const FEED_PAGE_SIZE = 10;

export interface FeedQuery {
  categoryId?: string | null;
  offset?: number;
  limit?: number;
}

export function feedPath(slug: string, { categoryId, offset = 0, limit = FEED_PAGE_SIZE }: FeedQuery = {}): string {
  const params = new URLSearchParams({ offset: String(offset), limit: String(limit) });
  if (categoryId) params.set("category_id", categoryId);
  return `/public/restaurants/${encodeURIComponent(slug)}/feed?${params.toString()}`;
}

export const publicMenuService = {
  feed: (slug: string, query: FeedQuery = {}, signal?: AbortSignal) =>
    apiFetch<Page<PublicFeedItem>>(feedPath(slug, query), { signal }),
};
