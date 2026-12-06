"use client";

import { useEffect, useState } from "react";

import { Alert } from "@/components/ui/Alert";
import { PageHeader } from "@/components/ui/PageHeader";
import { useSession } from "@/features/admin/SessionContext";

import { buildQrCode, publicMenuUrl, type QrCodeFiles } from "./qr";

const linkButton =
  "inline-flex min-h-11 items-center justify-center rounded-lg border border-border bg-surface px-4 font-semibold hover:bg-surface-muted";

/** RF08: QR Code that opens the public menu, downloadable as PNG and SVG. */
export function QrCodePanel() {
  const { session } = useSession();
  const { restaurant } = session;
  const [url, setUrl] = useState<string | null>(null);
  const [files, setFiles] = useState<QrCodeFiles | null>(null);
  const [svgHref, setSvgHref] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    const origin = process.env.NEXT_PUBLIC_PUBLIC_MENU_ORIGIN || window.location.origin;
    const address = publicMenuUrl(restaurant.slug, origin);
    setUrl(address);
    let objectUrl: string | null = null;
    let cancelled = false;
    buildQrCode(address)
      .then((result) => {
        if (cancelled) return;
        setFiles(result);
        objectUrl = URL.createObjectURL(new Blob([result.svg], { type: "image/svg+xml" }));
        setSvgHref(objectUrl);
      })
      .catch(() => setError("Não foi possível gerar o QR Code. Recarregue a página."));
    return () => {
      cancelled = true;
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [restaurant.slug]);

  const copy = async () => {
    if (!url) return;
    try {
      await navigator.clipboard.writeText(url);
      setCopied(true);
    } catch {
      setCopied(false);
    }
  };

  const fileName = `cardapio-${restaurant.slug}`;

  return (
    <>
      <PageHeader
        title="QR Code"
        description="Imprima ou compartilhe o QR Code para que os clientes abram o cardápio sem cadastro ou instalação."
      />
      {!restaurant.is_active ? (
        <Alert tone="warning">O estabelecimento está inativo: o cardápio público não será exibido até ser reativado.</Alert>
      ) : null}
      {error ? <Alert tone="error">{error}</Alert> : null}

      <div className="mt-4 grid gap-6 rounded-xl border border-border bg-surface p-6 sm:grid-cols-[minmax(0,18rem)_1fr]">
        <div className="flex aspect-square items-center justify-center rounded-lg bg-white p-2">
          {files ? (
            // eslint-disable-next-line @next/next/no-img-element
            <img src={files.pngDataUrl} alt={`QR Code que abre o cardápio público de ${restaurant.name}`} className="size-full" />
          ) : (
            <p role="status" className="text-ink-muted">
              Gerando QR Code…
            </p>
          )}
        </div>

        <div className="space-y-4">
          <div>
            <p className="font-semibold">Endereço do cardápio</p>
            <p className="mt-1 font-mono text-sm break-all">{url ?? "…"}</p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button type="button" onClick={() => void copy()} disabled={!url} className={linkButton}>
              Copiar endereço
            </button>
            {url ? (
              <a href={url} target="_blank" rel="noopener noreferrer" className={linkButton}>
                Abrir cardápio<span className="sr-only"> (abre em nova aba)</span>
              </a>
            ) : null}
          </div>
          <p aria-live="polite" className="text-sm text-success">
            {copied ? "Endereço copiado." : ""}
          </p>
          <div className="flex flex-wrap gap-2">
            {files ? (
              <a href={files.pngDataUrl} download={`${fileName}.png`} className={linkButton}>
                Baixar PNG
              </a>
            ) : null}
            {svgHref ? (
              <a href={svgHref} download={`${fileName}.svg`} className={linkButton}>
                Baixar SVG
              </a>
            ) : null}
          </div>
          <p className="text-sm text-ink-muted">
            Dica: imprima com pelo menos 3 cm de lado e teste a leitura com a câmera do celular antes de distribuir.
          </p>
        </div>
      </div>
    </>
  );
}
