import type { Metadata } from "next";

import { CategoriesManager } from "@/features/categories/CategoriesManager";

export const metadata: Metadata = { title: "Categorias" };

export default function CategoriesPage() {
  return <CategoriesManager />;
}
