import type { Metadata } from "next";

import { ProductsList } from "@/features/products/ProductsList";

export const metadata: Metadata = { title: "Produtos" };

export default function ProductsPage() {
  return <ProductsList />;
}
