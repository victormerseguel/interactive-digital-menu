"use client";

import { Alert } from "@/components/ui/Alert";
import { LoadingState } from "@/components/ui/LoadingState";
import { PageHeader } from "@/components/ui/PageHeader";
import { useAsync } from "@/hooks/useAsync";
import { categoriesService, productsService } from "@/services/catalog";

import { ProductForm } from "./ProductForm";

/** Loads categories (and the product when editing) before rendering the form. */
export function ProductEditor({ productId }: { productId?: string }) {
  const state = useAsync(
    () => Promise.all([categoriesService.list(), productId ? productsService.get(productId) : Promise.resolve(undefined)]),
    [productId],
  );
  const title = productId ? "Editar produto" : "Novo produto";

  return (
    <div>
      <PageHeader title={title} />
      {state.loading ? <LoadingState /> : null}
      {state.error ? <Alert tone="error" title="Erro ao carregar">{state.error}</Alert> : null}
      {state.data ? <ProductForm categories={state.data[0]} product={state.data[1]} /> : null}
    </div>
  );
}
