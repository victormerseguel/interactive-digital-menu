import type { Metadata } from "next";

import { PublicationsManager } from "@/features/publications/PublicationsManager";

export const metadata: Metadata = { title: "Publicações" };

export default function PublicationsPage() {
  return <PublicationsManager />;
}
