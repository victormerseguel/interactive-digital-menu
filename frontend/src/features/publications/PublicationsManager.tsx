"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";

import { Alert } from "@/components/ui/Alert";
import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/ui/EmptyState";
import { SelectField } from "@/components/ui/Field";
import { LiveRegion } from "@/components/ui/LiveRegion";
import { LoadingState } from "@/components/ui/LoadingState";
import { PageHeader } from "@/components/ui/PageHeader";
import { ReorderButtons } from "@/components/ui/ReorderButtons";
import { useAsync } from "@/hooks/useAsync";
import { ApiError } from "@/services/api";
import { move, productsService } from "@/services/catalog";
import { publicationsService } from "@/services/publications";

import { PublicationStatus } from "./PublicationStatus";

export function PublicationsManager() {
  const router = useRouter();
  const publications = useAsync(() => publicationsService.list());
  const products = useAsync(() => productsService.list({ limit: 100 }));
  const [productId, setProductId] = useState("");
  const [createError, setCreateError] = useState<string>();
  const [creating, setCreating] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [announcement, setAnnouncement] = useState("");

  const items = publications.data ?? [];
  const published = new Set(items.map((p) => p.product.id));
  const available = (products.data?.items ?? []).filter((p) => !published.has(p.id));

  async function handleCreate(event: FormEvent) {
    event.preventDefault();
    if (!productId) {
      setCreateError("Selecione o produto.");
      return;
    }
    setCreating(true);
    setCreateError(undefined);
    try {
      const created = await publicationsService.create(productId);
      router.push(`/admin/publications/${created.id}`);
    } catch (err) {
      setCreateError(err instanceof ApiError ? err.message : "Não foi possível criar a publicação.");
      setCreating(false);
    }
  }

  async function reorder(index: number, direction: -1 | 1) {
    const next = move(items, index, direction);
    setBusy(true);
    setError(null);
    try {
      await publicationsService.reorder(next.map((p) => p.id));
      publications.setData(next);
      const item = items[index];
      if (item) setAnnouncement(`${item.product.name} movida para a posição ${index + direction + 1} de ${items.length}.`);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Não foi possível reordenar.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader title="Publicações" description="Cada produto pode ter uma publicação com fotos, vídeos, textos e informações. A ordem abaixo é a ordem do cardápio." />
      <LiveRegion message={announcement} />

      <section aria-labelledby="new-publication" className="rounded-xl border border-border bg-surface p-5">
        <h2 id="new-publication" className="mb-3 text-lg font-semibold">
          Nova publicação
        </h2>
        {products.data && products.data.total === 0 ? (
          <p className="text-ink-muted">
            Cadastre um <Link href="/admin/products/new" className="underline">produto</Link> antes de criar publicações.
          </p>
        ) : products.data && available.length === 0 ? (
          <p className="text-ink-muted">Todos os produtos já possuem publicação.</p>
        ) : (
          <form onSubmit={handleCreate} noValidate className="flex flex-wrap items-end gap-3">
            <SelectField label="Produto" value={productId} onChange={(e) => setProductId(e.target.value)} error={createError} className="min-w-64">
              <option value="">Selecione…</option>
              {available.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name}
                </option>
              ))}
            </SelectField>
            <Button type="submit" loading={creating} loadingText="Criando…">
              Criar publicação
            </Button>
          </form>
        )}
      </section>

      {error ? <Alert tone="error" title="Atenção">{error}</Alert> : null}
      {publications.loading && !publications.data ? <LoadingState /> : null}
      {publications.error ? (
        <Alert tone="error" title="Erro ao carregar">
          {publications.error} <Button variant="ghost" onClick={() => void publications.reload()}>Tentar novamente</Button>
        </Alert>
      ) : null}
      {publications.data && items.length === 0 ? (
        <EmptyState title="Nenhuma publicação criada" description="Crie a primeira publicação escolhendo um produto acima." />
      ) : null}
      {items.length ? (
        <ol className="space-y-3" aria-label="Publicações na ordem do cardápio">
          {items.map((publication, index) => {
            const cover = publication.slides.find((s) => s.content_type === "image" || (s.content_type === "video" && s.poster_url));
            const coverUrl = cover?.content_type === "image" ? cover.media_url : cover?.poster_url;
            return (
              <li key={publication.id} className="flex flex-wrap items-center gap-4 rounded-xl border border-border bg-surface p-4">
                <span className="w-8 text-center text-lg font-bold tabular-nums text-ink-muted" aria-hidden="true">
                  {index + 1}
                </span>
                <span className="block size-16 shrink-0 overflow-hidden rounded-lg bg-surface-muted">
                  {coverUrl ? (
                    // eslint-disable-next-line @next/next/no-img-element
                    <img src={coverUrl} alt="" loading="lazy" className="size-full object-cover" />
                  ) : null}
                </span>
                <div className="min-w-0 flex-1">
                  <Link href={`/admin/publications/${publication.id}`} className="font-semibold underline-offset-2 hover:underline">
                    {publication.product.name}
                  </Link>
                  <p className="text-sm text-ink-muted">
                    {publication.product.category_name} · {publication.slides.length} {publication.slides.length === 1 ? "tela" : "telas"}
                    {!publication.product.is_available ? " · produto indisponível" : ""}
                  </p>
                </div>
                <PublicationStatus publication={publication} />
                <ReorderButtons
                  itemLabel={publication.product.name}
                  isFirst={index === 0}
                  isLast={index === items.length - 1}
                  disabled={busy}
                  onMove={(d) => void reorder(index, d)}
                />
              </li>
            );
          })}
        </ol>
      ) : null}
    </div>
  );
}
