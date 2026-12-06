"use client";

import Link from "next/link";
import { useState } from "react";

import { Alert } from "@/components/ui/Alert";
import { Button } from "@/components/ui/Button";
import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import { EmptyState } from "@/components/ui/EmptyState";
import { SelectField, TextField } from "@/components/ui/Field";
import { LoadingState } from "@/components/ui/LoadingState";
import { PageHeader } from "@/components/ui/PageHeader";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { useSession } from "@/features/admin/SessionContext";
import { useAsync } from "@/hooks/useAsync";
import { formatPrice } from "@/lib/format";
import { ApiError } from "@/services/api";
import { categoriesService, productsService } from "@/services/catalog";
import type { Product } from "@/types/api";

import { AvailabilityToggle } from "./AvailabilityToggle";

const PAGE_SIZE = 20;

export function ProductsList() {
  const { session, can } = useSession();
  const canManage = can("manage_products");
  const currency = session.restaurant.currency;
  const [categoryId, setCategoryId] = useState("");
  const [search, setSearch] = useState("");
  const [appliedSearch, setAppliedSearch] = useState("");
  const [offset, setOffset] = useState(0);
  const [feedback, setFeedback] = useState<{ tone: "success" | "error"; text: string } | null>(null);
  const [toDelete, setToDelete] = useState<Product | null>(null);
  const [deleting, setDeleting] = useState(false);

  const categories = useAsync(() => categoriesService.list());
  const products = useAsync(
    () => productsService.list({ category_id: categoryId || undefined, q: appliedSearch || undefined, offset, limit: PAGE_SIZE }),
    [categoryId, appliedSearch, offset],
  );

  function replaceProduct(updated: Product) {
    products.setData((current) =>
      current ? { ...current, items: current.items.map((p) => (p.id === updated.id ? updated : p)) } : current!,
    );
    setFeedback({
      tone: "success",
      text: `“${updated.name}” agora está ${updated.is_available ? "disponível" : "indisponível"} no cardápio.`,
    });
  }

  async function handleDelete() {
    if (!toDelete) return;
    setDeleting(true);
    try {
      await productsService.remove(toDelete.id);
      setFeedback({ tone: "success", text: `Produto “${toDelete.name}” excluído.` });
      await products.reload();
    } catch (err) {
      setFeedback({ tone: "error", text: err instanceof ApiError ? err.message : "Não foi possível excluir." });
    } finally {
      setDeleting(false);
      setToDelete(null);
    }
  }

  const page = products.data;
  const hasCategories = (categories.data?.length ?? 0) > 0;

  return (
    <div>
      <PageHeader
        title="Produtos"
        description="Cadastre preços, ingredientes e alergênicos. A disponibilidade pode ser alterada a qualquer momento."
        actions={
          canManage && hasCategories ? (
            <Link href="/admin/products/new" className="inline-flex min-h-11 items-center rounded-lg bg-ink px-4 font-semibold text-white hover:bg-black">
              Novo produto
            </Link>
          ) : null
        }
      />
      {feedback ? (
        <Alert tone={feedback.tone} title={feedback.tone === "success" ? "Pronto" : "Algo deu errado"} className="mb-4">
          {feedback.text}
        </Alert>
      ) : null}

      <form
        role="search"
        className="mb-6 grid gap-4 rounded-xl border border-border bg-surface p-4 sm:grid-cols-[1fr_1fr_auto] sm:items-end"
        onSubmit={(e) => {
          e.preventDefault();
          setOffset(0);
          setAppliedSearch(search.trim());
        }}
      >
        <TextField label="Buscar pelo nome" type="search" value={search} onChange={(e) => setSearch(e.target.value)} maxLength={100} />
        <SelectField
          label="Categoria"
          value={categoryId}
          onChange={(e) => {
            setOffset(0);
            setCategoryId(e.target.value);
          }}
        >
          <option value="">Todas as categorias</option>
          {categories.data?.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
            </option>
          ))}
        </SelectField>
        <Button type="submit" variant="secondary">
          Filtrar
        </Button>
      </form>

      {products.loading && !page ? <LoadingState /> : null}
      {products.error ? <Alert tone="error" title="Erro ao carregar">{products.error}</Alert> : null}
      {!categories.loading && !hasCategories ? (
        <EmptyState
          title="Cadastre uma categoria primeiro"
          description="Todo produto pertence a uma categoria."
          action={
            <Link href="/admin/categories" className="font-semibold underline underline-offset-4">
              Ir para categorias
            </Link>
          }
        />
      ) : null}
      {page && page.items.length === 0 && hasCategories ? (
        <EmptyState title="Nenhum produto encontrado" description={appliedSearch || categoryId ? "Ajuste os filtros." : "Cadastre o primeiro produto."} />
      ) : null}

      {page && page.items.length > 0 ? (
        <div className="overflow-x-auto rounded-xl border border-border bg-surface">
          <table className="w-full min-w-[44rem] text-left">
            <caption className="sr-only">Produtos cadastrados ({page.total})</caption>
            <thead className="border-b border-border bg-surface-muted text-sm text-ink-muted">
              <tr>
                <th scope="col" className="px-4 py-3 font-semibold">Produto</th>
                <th scope="col" className="px-4 py-3 font-semibold">Categoria</th>
                <th scope="col" className="px-4 py-3 text-right font-semibold">Preço</th>
                <th scope="col" className="px-4 py-3 font-semibold">Disponibilidade</th>
                <th scope="col" className="px-4 py-3 font-semibold">Situação</th>
                <th scope="col" className="px-4 py-3 font-semibold"><span className="sr-only">Ações</span></th>
              </tr>
            </thead>
            <tbody>
              {page.items.map((product) => (
                <tr key={product.id} className="border-b border-border last:border-0">
                  <th scope="row" className="px-4 py-3 font-semibold">
                    {product.name}
                  </th>
                  <td className="px-4 py-3 text-ink-muted">{product.category?.name}</td>
                  <td className="px-4 py-3 text-right tabular-nums">{formatPrice(product.price, currency)}</td>
                  <td className="px-2 py-1">
                    {can("change_availability") ? (
                      <AvailabilityToggle
                        product={product}
                        onChange={replaceProduct}
                        onError={(text) => setFeedback({ tone: "error", text })}
                      />
                    ) : (
                      <StatusBadge tone={product.is_available ? "success" : "warning"}>
                        {product.is_available ? "Disponível" : "Indisponível"}
                      </StatusBadge>
                    )}
                  </td>
                  <td className="px-4 py-3">
                    <StatusBadge tone={product.is_active ? "success" : "neutral"}>{product.is_active ? "Ativo" : "Inativo"}</StatusBadge>
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex justify-end gap-2">
                      {canManage ? (
                        <>
                          <Link
                            href={`/admin/products/${product.id}`}
                            className="inline-flex min-h-11 items-center rounded-lg border border-border px-3 font-medium hover:bg-surface-muted"
                            aria-label={`Editar ${product.name}`}
                          >
                            Editar
                          </Link>
                          <Button variant="ghost" className="text-danger" onClick={() => setToDelete(product)} aria-label={`Excluir ${product.name}`}>
                            Excluir
                          </Button>
                        </>
                      ) : null}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}

      {page && page.total > PAGE_SIZE ? (
        <nav aria-label="Paginação de produtos" className="mt-4 flex items-center justify-between gap-4">
          <Button variant="secondary" disabled={offset === 0} onClick={() => setOffset(Math.max(0, offset - PAGE_SIZE))}>
            Anterior
          </Button>
          <p className="text-ink-muted">
            {offset + 1}–{Math.min(offset + PAGE_SIZE, page.total)} de {page.total}
          </p>
          <Button variant="secondary" disabled={offset + PAGE_SIZE >= page.total} onClick={() => setOffset(offset + PAGE_SIZE)}>
            Próxima
          </Button>
        </nav>
      ) : null}

      <ConfirmDialog
        open={toDelete !== null}
        title="Excluir produto?"
        description={`“${toDelete?.name ?? ""}” e a publicação associada serão excluídos. Esta ação não pode ser desfeita.`}
        confirmLabel="Excluir"
        busy={deleting}
        onConfirm={() => void handleDelete()}
        onCancel={() => setToDelete(null)}
      />
    </div>
  );
}
