import type { Metadata } from "next";

import { PublicationEditor } from "@/features/publications/PublicationEditor";

export const metadata: Metadata = { title: "Editar publicação" };

export default async function PublicationPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <PublicationEditor publicationId={id} />;
}
