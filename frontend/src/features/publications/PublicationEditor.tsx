"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { Alert } from "@/components/ui/Alert";
import { Button } from "@/components/ui/Button";
import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import { LiveRegion } from "@/components/ui/LiveRegion";
import { LoadingState } from "@/components/ui/LoadingState";
import { PageHeader } from "@/components/ui/PageHeader";
import { ReorderButtons } from "@/components/ui/ReorderButtons";
import { useSession } from "@/features/admin/SessionContext";
import { MediaThumb } from "@/features/media/MediaPicker";
import { useAsync } from "@/hooks/useAsync";
import { brandThemeStyle } from "@/lib/theme";
import { ApiError } from "@/services/api";
import { move } from "@/services/catalog";
import { CONTENT_TYPE_LABELS, publicationsService } from "@/services/publications";
import type { Publication, Slide } from "@/types/api";

import { PublicationPreview } from "./PublicationPreview";
import { PublicationStatus } from "./PublicationStatus";
import { SlideForm, slideToValues, valuesToChanges, valuesToInput } from "./SlideForm";

const MAX_SLIDES = 10;

function hasAudiovisual(publication: Publication): boolean {
  return publication.slides.some((s) => s.content_type === "image" || s.content_type === "video");
}

export function PublicationEditor({ publicationId }: { publicationId: string }) {
  const router = useRouter();
  const { session, can } = useSession();
  const state = useAsync(() => publicationsService.get(publicationId), [publicationId]);
  const [editing, setEditing] = useState<string | null>(null);
  const [message, setMessage] = useState<{ tone: "success" | "error"; text: string } | null>(null);
  const [announcement, setAnnouncement] = useState("");
  const [busy, setBusy] = useState(false);
  const [confirm, setConfirm] = useState<{ kind: "slide"; slide: Slide } | { kind: "publication" } | null>(null);
  const canDelete = can("delete_publications");
  const restaurant = session.restaurant;

  if (state.loading && !state.data) return <LoadingState />;
  if (state.error || !state.data)
    return (
      <Alert tone="error" title="Publicação não encontrada">
        {state.error ?? "Verifique o endereço."} <Link href="/admin/publications" className="underline">Voltar às publicações</Link>
      </Alert>
    );

  const publication = state.data;
  const slides = publication.slides;

  async function run(action: () => Promise<Publication | void>, success?: string) {
    setBusy(true);
    setMessage(null);
    try {
      const result = await action();
      if (result) state.setData(result);
      if (success) setMessage({ tone: "success", text: success });
    } catch (err) {
      setMessage({ tone: "error", text: err instanceof ApiError ? err.message : "Não foi possível concluir a ação." });
    } finally {
      setBusy(false);
    }
  }

  async function moveSlide(index: number, direction: -1 | 1) {
    const next = move(slides, index, direction);
    const slide = slides[index];
    await run(() => publicationsService.reorderSlides(publication.id, next.map((s) => s.id)));
    if (slide) setAnnouncement(`${CONTENT_TYPE_LABELS[slide.content_type]} movida para a posição ${index + direction + 1} de ${slides.length}.`);
  }

  return (
    <div>
      <p className="mb-2">
        <Link href="/admin/publications" className="text-ink-muted underline">
          ← Publicações
        </Link>
      </p>
      <PageHeader
        title={publication.product.name}
        description={`Categoria: ${publication.product.category_name}`}
        actions={
          <>
            {publication.is_active ? (
              <Button variant="secondary" loading={busy} onClick={() => run(() => publicationsService.setActive(publication.id, false), "Publicação desativada.")}>
                Desativar
              </Button>
            ) : (
              <Button
                loading={busy}
                disabled={!hasAudiovisual(publication)}
                aria-describedby={!hasAudiovisual(publication) ? "activate-hint" : undefined}
                onClick={() => run(() => publicationsService.setActive(publication.id, true), "Publicação ativada.")}
              >
                Ativar publicação
              </Button>
            )}
            {canDelete ? (
              <Button variant="danger" onClick={() => setConfirm({ kind: "publication" })}>
                Excluir
              </Button>
            ) : null}
          </>
        }
      />
      <div className="mb-4 flex flex-wrap items-center gap-3">
        <PublicationStatus publication={publication} />
        {!hasAudiovisual(publication) ? (
          <p id="activate-hint" className="text-sm text-ink-muted">
            Adicione pelo menos uma foto ou vídeo para ativar.
          </p>
        ) : null}
      </div>
      {message ? (
        <Alert tone={message.tone} title={message.tone === "success" ? "Pronto" : "Atenção"} className="mb-4">
          {message.text}
        </Alert>
      ) : null}
      <LiveRegion message={announcement} />

      <div className="grid gap-8 lg:grid-cols-[1fr_20rem]">
        <div className="space-y-8">
          <section aria-labelledby="slides-heading">
            <h2 id="slides-heading" className="mb-3 text-lg font-semibold">
              Telas ({slides.length} de {MAX_SLIDES})
            </h2>
            <ol className="space-y-3">
              {slides.map((slide, index) => {
                const label = `Tela ${index + 1}: ${CONTENT_TYPE_LABELS[slide.content_type]}`;
                return (
                  <li key={slide.id} className="rounded-xl border border-border bg-surface p-4">
                    <div className="flex flex-wrap items-start gap-4">
                      <span className="block size-16 shrink-0 overflow-hidden rounded-lg bg-surface-muted">
                        {slide.media_url ? (
                          <MediaThumb asset={{ url: slide.media_url, kind: slide.content_type === "video" ? "video" : "image" }} />
                        ) : (
                          <span aria-hidden="true" className="flex size-full items-center justify-center text-2xl">
                            {slide.content_type === "text" ? "T" : "ℹ"}
                          </span>
                        )}
                      </span>
                      <div className="min-w-0 flex-1">
                        <p className="font-semibold">{label}</p>
                        {slide.alt_text ? <p className="truncate text-sm text-ink-muted">Alt: {slide.alt_text}</p> : null}
                        {slide.caption ? <p className="truncate text-sm text-ink-muted">{slide.caption}</p> : null}
                      </div>
                      <div className="flex flex-wrap gap-2">
                        <ReorderButtons
                          itemLabel={label}
                          isFirst={index === 0}
                          isLast={index === slides.length - 1}
                          disabled={busy}
                          onMove={(d) => void moveSlide(index, d)}
                        />
                        {slide.content_type !== "product_info" ? (
                          <Button variant="secondary" onClick={() => setEditing(editing === slide.id ? null : slide.id)} aria-expanded={editing === slide.id} aria-label={`Editar ${label}`}>
                            Editar
                          </Button>
                        ) : null}
                        {canDelete ? (
                          <Button variant="ghost" onClick={() => setConfirm({ kind: "slide", slide })} aria-label={`Excluir ${label}`}>
                            Excluir
                          </Button>
                        ) : null}
                      </div>
                    </div>
                    {editing === slide.id ? (
                      <div className="mt-4 border-t border-border pt-4">
                        <SlideForm
                          initial={slideToValues(slide)}
                          lockType
                          submitLabel="Salvar tela"
                          onCancel={() => setEditing(null)}
                          onSubmit={async (values) => {
                            state.setData(await publicationsService.updateSlide(publication.id, slide.id, valuesToChanges(values)));
                            setEditing(null);
                            setMessage({ tone: "success", text: "Tela atualizada." });
                          }}
                        />
                      </div>
                    ) : null}
                  </li>
                );
              })}
            </ol>
          </section>

          {slides.length < MAX_SLIDES ? (
            <section aria-labelledby="new-slide-heading" className="rounded-xl border border-border bg-surface p-5">
              <h2 id="new-slide-heading" className="mb-4 text-lg font-semibold">
                Nova tela
              </h2>
              <SlideForm
                submitLabel="Adicionar tela"
                onSubmit={async (values) => {
                  state.setData(await publicationsService.addSlide(publication.id, valuesToInput(values)));
                  setMessage({ tone: "success", text: "Tela adicionada." });
                }}
              />
            </section>
          ) : (
            <p className="text-ink-muted">Limite de {MAX_SLIDES} telas atingido.</p>
          )}
        </div>

        <div className="lg:sticky lg:top-6 lg:self-start">
          <PublicationPreview
            publication={publication}
            currency={restaurant.currency}
            style={brandThemeStyle({ primaryColor: restaurant.primary_color ?? "", accentColor: restaurant.accent_color ?? "" })}
          />
        </div>
      </div>

      <ConfirmDialog
        open={confirm !== null}
        title={confirm?.kind === "publication" ? "Excluir publicação?" : "Excluir tela?"}
        description={
          confirm?.kind === "publication"
            ? "A publicação e todas as suas telas serão removidas. As mídias continuam na biblioteca."
            : "A tela será removida da publicação. A mídia continua na biblioteca."
        }
        confirmLabel="Excluir"
        busy={busy}
        onCancel={() => setConfirm(null)}
        onConfirm={() => {
          const current = confirm;
          setConfirm(null);
          if (current?.kind === "publication") {
            void run(async () => {
              await publicationsService.remove(publication.id);
              router.push("/admin/publications");
            });
          } else if (current?.kind === "slide") {
            void run(() => publicationsService.removeSlide(publication.id, current.slide.id), "Tela excluída.");
          }
        }}
      />
    </div>
  );
}
