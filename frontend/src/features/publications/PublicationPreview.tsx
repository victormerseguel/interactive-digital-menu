"use client";

import { useRef, useState, type CSSProperties } from "react";

import { SlideRenderer } from "@/features/menu/SlideRenderer";
import type { Publication } from "@/types/api";

/** Phone-sized preview with horizontal scroll snap and explicit buttons. */
export function PublicationPreview({ publication, currency, style }: { publication: Publication; currency: string; style?: CSSProperties }) {
  const track = useRef<HTMLDivElement>(null);
  const [index, setIndex] = useState(0);
  const total = publication.slides.length;
  const current = Math.min(index, Math.max(total - 1, 0));

  function go(target: number) {
    const el = track.current;
    if (!el || target < 0 || target >= total) return;
    el.scrollTo({ left: target * el.clientWidth, behavior: "smooth" });
    setIndex(target);
  }

  return (
    <section aria-label="Pré-visualização da publicação" style={style} className="mx-auto w-full max-w-[20rem]">
      <div className="overflow-hidden rounded-[2rem] border-8 border-ink bg-black shadow-lg">
        <div
          ref={track}
          onScroll={(e) => {
            const el = e.currentTarget;
            if (el.clientWidth) setIndex(Math.round(el.scrollLeft / el.clientWidth));
          }}
          className="flex aspect-[9/16] snap-x snap-mandatory overflow-x-auto overscroll-x-contain [scrollbar-width:none]"
        >
          {publication.slides.map((slide, i) => (
            <div key={slide.id} className="h-full w-full shrink-0 snap-start" aria-hidden={i !== current} inert={i !== current}>
              <SlideRenderer slide={slide} product={publication.product} currency={currency} />
            </div>
          ))}
        </div>
      </div>
      <div className="mt-3 flex items-center justify-between gap-2">
        <button type="button" onClick={() => go(current - 1)} disabled={current === 0} className="inline-flex min-h-11 items-center rounded-lg border border-border bg-surface px-3 disabled:opacity-40" aria-label="Tela anterior">
          ←
        </button>
        <p aria-live="polite" className="text-sm font-medium">
          {total ? `Tela ${current + 1} de ${total}` : "Sem telas"}
        </p>
        <button type="button" onClick={() => go(current + 1)} disabled={current >= total - 1} className="inline-flex min-h-11 items-center rounded-lg border border-border bg-surface px-3 disabled:opacity-40" aria-label="Próxima tela">
          →
        </button>
      </div>
    </section>
  );
}
