import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { cache } from "react";

import { PublicMenu } from "@/features/public-menu/PublicMenu";
import { ServerApiError, serverFetch } from "@/lib/server-api";
import { feedPath } from "@/services/public-menu";
import type { Page, PublicFeedItem, PublicRestaurant } from "@/types/api";

const SLUG_PATTERN = /^[a-z0-9-]{1,80}$/i;
/** Matches the backend's public Cache-Control max-age. */
const REVALIDATE_SECONDS = 15;

const loadMenu = cache(async (slug: string) => {
  if (!SLUG_PATTERN.test(slug)) notFound();
  try {
    const [restaurant, initialPage] = await Promise.all([
      serverFetch<PublicRestaurant>(`/public/restaurants/${encodeURIComponent(slug)}`, { revalidate: REVALIDATE_SECONDS }),
      serverFetch<Page<PublicFeedItem>>(feedPath(slug), { revalidate: REVALIDATE_SECONDS }),
    ]);
    return { restaurant, initialPage };
  } catch (error) {
    if (error instanceof ServerApiError && (error.status === 404 || error.status === 422)) notFound();
    throw error;
  }
});

interface Params {
  params: Promise<{ slug: string }>;
}

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const { restaurant } = await loadMenu((await params).slug);
  return {
    title: { absolute: `Cardápio · ${restaurant.name}` },
    description: `Cardápio digital de ${restaurant.name}: produtos em fotos e vídeos, sem cadastro ou instalação.`,
  };
}

export default async function PublicMenuPage({ params }: Params) {
  const { restaurant, initialPage } = await loadMenu((await params).slug);
  return <PublicMenu restaurant={restaurant} initialPage={initialPage} />;
}
