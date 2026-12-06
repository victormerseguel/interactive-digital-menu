import type { Metadata } from "next";

import { ProductEditor } from "@/features/products/ProductEditor";

export const metadata: Metadata = { title: "Novo produto" };

export default function NewProductPage() {
  return <ProductEditor />;
}
