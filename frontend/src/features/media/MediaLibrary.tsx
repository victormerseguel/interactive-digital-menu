"use client";

import { useState } from "react";

import { Alert } from "@/components/ui/Alert";
import { Button } from "@/components/ui/Button";
import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import { EmptyState } from "@/components/ui/EmptyState";
import { LoadingState } from "@/components/ui/LoadingState";
import { PageHeader } from "@/components/ui/PageHeader";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { useSession } from "@/features/admin/SessionContext";
import { useAsync } from "@/hooks/useAsync";
import { ApiError } from "@/services/api";
import { mediaService } from "@/services/publications";
import type { MediaAsset } from "@/types/api";

import { MediaThumb } from "./MediaPicker";
import { MediaUploadButton } from "./MediaUploadButton";

function formatSize(bytes: number): string {
  return bytes >= 1024 * 1024 ? `${(bytes / 1024 / 1024).toFixed(1).replace(".", ",")} MB` : `${Math.max(1, Math.round(bytes / 1024))} KB`;
}

export function MediaLibrary() {
  const { can } = useSession();
  const media = useAsync(() => mediaService.list(0, 100));
  const [confirm, setConfirm] = useState<MediaAsset | null>(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<{ tone: "success" | "error"; text: string } | null>(null);

  async function remove(asset: MediaAsset) {
    setBusy(true);
    try {
      await mediaService.remove(asset.id);
      setMessage({ tone: "success", text: "Mídia excluída." });
      await media.reload();
    } catch (err) {
      setMessage({ tone: "error", text: err instanceof ApiError ? err.message : "Não foi possível excluir." });
    } finally {
      setBusy(false);
      setConfirm(null);
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader title="Mídias" description="Fotos e vídeos disponíveis para as publicações. Imagens são otimizadas automaticamente." />
      <MediaUploadButton
        onUploaded={() => {
          setMessage({ tone: "success", text: "Arquivo enviado." });
          void media.reload();
        }}
      />
      {message ? <Alert tone={message.tone} title={message.tone === "success" ? "Pronto" : "Atenção"}>{message.text}</Alert> : null}
      {media.loading && !media.data ? <LoadingState /> : null}
      {media.error ? <Alert tone="error" title="Erro ao carregar">{media.error}</Alert> : null}
      {media.data && media.data.items.length === 0 ? <EmptyState title="Nenhuma mídia enviada" /> : null}
      {media.data?.items.length ? (
        <ul className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
          {media.data.items.map((asset, index) => {
            const name = asset.original_name ?? `${asset.kind === "image" ? "Imagem" : "Vídeo"} ${index + 1}`;
            return (
              <li key={asset.id} className="overflow-hidden rounded-xl border border-border bg-surface">
                <span className="block aspect-square bg-surface-muted">
                  <MediaThumb asset={asset} />
                </span>
                <div className="space-y-2 p-3">
                  <p className="truncate font-medium" title={name}>
                    {name}
                  </p>
                  <p className="text-sm text-ink-muted">
                    {asset.kind === "image" ? "Imagem" : "Vídeo"} · {formatSize(asset.size_bytes)}
                    {asset.width ? ` · ${asset.width}×${asset.height}` : ""}
                  </p>
                  {asset.in_use ? <StatusBadge tone="success">Em uso</StatusBadge> : <StatusBadge tone="neutral">Não utilizada</StatusBadge>}
                  {can("delete_media") && !asset.in_use ? (
                    <Button variant="ghost" className="w-full" onClick={() => setConfirm(asset)} aria-label={`Excluir ${name}`}>
                      Excluir
                    </Button>
                  ) : null}
                </div>
              </li>
            );
          })}
        </ul>
      ) : null}
      <ConfirmDialog
        open={confirm !== null}
        title="Excluir mídia?"
        description="O arquivo será removido definitivamente do armazenamento."
        confirmLabel="Excluir"
        busy={busy}
        onCancel={() => setConfirm(null)}
        onConfirm={() => confirm && void remove(confirm)}
      />
    </div>
  );
}
