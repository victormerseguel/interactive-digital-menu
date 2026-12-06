import type { Metadata } from "next";

import { MediaLibrary } from "@/features/media/MediaLibrary";

export const metadata: Metadata = { title: "Mídias" };

export default function MediaPage() {
  return <MediaLibrary />;
}
