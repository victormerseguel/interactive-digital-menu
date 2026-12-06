"use client";

import { useEffect, useRef } from "react";

import { Alert } from "@/components/ui/Alert";
import { Button } from "@/components/ui/Button";
import { LoadingState } from "@/components/ui/LoadingState";
import { useAsync } from "@/hooks/useAsync";
import { cn } from "@/lib/cn";
import { mediaService } from "@/services/publications";
import type { MediaAsset, MediaKind } from "@/types/api";

import { MediaUploadButton } from "./MediaUploadButton";

interface Props {
  open: boolean;
  kind: MediaKind;
  selectedId?: string | null;
  title: string;
  onSelect: (asset: MediaAsset) => void;
  onClose: () => void;
}

export function MediaThumb({ asset, className }: { asset: Pick<MediaAsset, "url" | "kind">; className?: string }) {
  return asset.kind === "image" ? (
    // eslint-disable-next-line @next/next/no-img-element
    <img src={asset.url} alt="" loading="lazy" className={cn("size-full object-cover", className)} />
  ) : (
    <video src={asset.url} preload="metadata" muted playsInline className={cn("size-full object-cover", className)} />
  );
}

/** Modal library of the restaurant's media, filtered by kind, with upload. */
export function MediaPicker({ open, kind, selectedId, title, onSelect, onClose }: Props) {
  const ref = useRef<HTMLDialogElement>(null);
  const media = useAsync(() => (open ? mediaService.list(0, 100) : Promise.resolve(undefined)), [open]);
  const items = (media.data?.items ?? []).filter((m) => m.kind === kind);

  useEffect(() => {
    const dialog = ref.current;
    if (!dialog) return;
    if (open && !dialog.open) {
      if (typeof dialog.showModal === "function") dialog.showModal();
      else dialog.setAttribute("open", "");
    } else if (!open && dialog.open) {
      if (typeof dialog.close === "function") dialog.close();
      else dialog.removeAttribute("open");
    }
  }, [open]);

  return (
    <dialog
      ref={ref}
      aria-labelledby="media-picker-title"
      onCancel={(e) => {
        e.preventDefault();
        onClose();
      }}
      className="m-auto max-h-[90dvh] w-[min(48rem,calc(100%-2rem))] rounded-xl border border-border bg-surface p-0 text-ink shadow-xl backdrop:bg-black/50"
    >
      <div className="flex items-center justify-between gap-4 border-b border-border p-4">
        <h2 id="media-picker-title" className="text-lg font-semibold">
          {title}
        </h2>
        <Button variant="ghost" onClick={onClose}>
          Fechar
        </Button>
      </div>
      <div className="space-y-4 p-4">
        <MediaUploadButton
          kind={kind}
          label={kind === "image" ? "Enviar nova imagem" : "Enviar novo vídeo"}
          onUploaded={(asset) => {
            onSelect(asset);
            void media.reload();
          }}
        />
        {media.loading && !media.data ? <LoadingState /> : null}
        {media.error ? <Alert tone="error" title="Erro ao carregar">{media.error}</Alert> : null}
        {media.data && items.length === 0 ? (
          <p className="text-ink-muted">Nenhum{kind === "image" ? "a imagem" : " vídeo"} na biblioteca ainda.</p>
        ) : null}
        {items.length ? (
          <ul className="grid grid-cols-2 gap-3 sm:grid-cols-4" aria-label="Biblioteca de mídias">
            {items.map((asset, index) => {
              const selected = asset.id === selectedId;
              const name = asset.original_name ?? `${kind === "image" ? "Imagem" : "Vídeo"} ${index + 1}`;
              return (
                <li key={asset.id}>
                  <button
                    type="button"
                    onClick={() => onSelect(asset)}
                    aria-pressed={selected}
                    aria-label={`Selecionar ${name}`}
                    className={cn(
                      "block aspect-square w-full overflow-hidden rounded-lg border-2 bg-surface-muted",
                      selected ? "border-ink" : "border-transparent hover:border-border",
                    )}
                  >
                    <MediaThumb asset={asset} />
                  </button>
                  <p className="mt-1 truncate text-sm text-ink-muted" title={name}>
                    {selected ? "✓ " : ""}
                    {name}
                  </p>
                </li>
              );
            })}
          </ul>
        ) : null}
      </div>
    </dialog>
  );
}
