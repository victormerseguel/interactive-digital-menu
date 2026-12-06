"use client";

import { useId, useRef, useState } from "react";

import { Spinner } from "@/components/ui/Button";
import { ApiError } from "@/services/api";
import { ACCEPTED_MEDIA, MEDIA_LIMITS, mediaService, validateMediaFile } from "@/services/publications";
import type { MediaAsset, MediaKind } from "@/types/api";

interface Props {
  kind?: MediaKind;
  onUploaded: (asset: MediaAsset) => void;
  label?: string;
}

/** File input styled as a button; validates type and size before sending. */
export function MediaUploadButton({ kind, onUploaded, label = "Enviar arquivo" }: Props) {
  const id = useId();
  const input = useRef<HTMLInputElement>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const accept = kind ? MEDIA_LIMITS[kind].types.join(",") : ACCEPTED_MEDIA;
  const hint = kind === "image"
    ? "JPEG, PNG ou WebP até 8 MB."
    : kind === "video"
      ? "MP4 ou WebM até 50 MB."
      : "Imagens JPEG, PNG ou WebP até 8 MB; vídeos MP4 ou WebM até 50 MB.";

  async function handleChange(files: FileList | null) {
    const file = files?.[0];
    if (!file) return;
    const problem = validateMediaFile(file, kind);
    if (problem) {
      setError(problem);
      if (input.current) input.current.value = "";
      return;
    }
    setBusy(true);
    setError(null);
    try {
      onUploaded(await mediaService.upload(file));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Não foi possível enviar o arquivo.");
    } finally {
      setBusy(false);
      if (input.current) input.current.value = "";
    }
  }

  return (
    <div className="flex flex-col gap-1">
      <label
        htmlFor={id}
        className="inline-flex min-h-11 w-fit cursor-pointer items-center gap-2 rounded-lg border border-border bg-surface px-4 font-semibold hover:bg-surface-muted has-[:focus-visible]:outline-3 has-[:focus-visible]:outline-focus"
      >
        {busy ? <Spinner /> : <span aria-hidden="true">⇪</span>}
        {busy ? "Enviando…" : label}
        <input
          ref={input}
          id={id}
          type="file"
          accept={accept}
          className="sr-only"
          disabled={busy}
          aria-describedby={`${id}-hint${error ? ` ${id}-error` : ""}`}
          onChange={(e) => void handleChange(e.target.files)}
        />
      </label>
      <p id={`${id}-hint`} className="text-sm text-ink-muted">
        {hint}
      </p>
      {error ? (
        <p id={`${id}-error`} role="alert" className="text-sm font-medium text-danger">
          ⚠ {error}
        </p>
      ) : null}
    </div>
  );
}
