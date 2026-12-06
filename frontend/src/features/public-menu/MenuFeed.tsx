"use client";

import { useCallback, useEffect, useRef, useState, type KeyboardEvent, type ReactNode, type UIEvent } from "react";

import { LiveRegion } from "@/components/ui/LiveRegion";
import { SlideRenderer } from "@/features/menu/SlideRenderer";
import { useReducedMotion } from "@/hooks/useReducedMotion";
import { cn } from "@/lib/cn";
import { formatPrice, formatPriceForSpeech } from "@/lib/format";
import { ApiError } from "@/services/api";
import { publicMenuService } from "@/services/public-menu";
import type { Page, PublicFeedItem, PublicRestaurant } from "@/types/api";

import { CategoryFilter } from "./CategoryFilter";
import {
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  ChevronUp,
  InfoIcon,
  PauseIcon,
  PlayIcon,
  SoundOffIcon,
  SoundOnIcon,
} from "./icons";
import { clamp, describePosition, infoSlideIndex, slideLabel } from "./navigation";

interface Props {
  restaurant: PublicRestaurant;
  initialPage: Page<PublicFeedItem>;
}

/** Products this close to the end of the loaded list trigger the next page. */
const PREFETCH_DISTANCE = 3;
/** Programmatic scrolls ignore intermediate scroll events until they settle. */
const SCROLL_SETTLE_MS = 900;

/**
 * Full-screen feed (RF09): products stacked vertically, each with its slides side by side.
 * Gestures use CSS scroll snap; every gesture has a button and keyboard equivalent.
 * The feed is finite: no wrap-around at either end.
 */
export function MenuFeed({ restaurant, initialPage }: Props) {
  const reducedMotion = useReducedMotion();
  const [items, setItems] = useState(initialPage.items);
  const [total, setTotal] = useState(initialPage.total);
  const [categoryId, setCategoryId] = useState<string | null>(null);
  const [index, setIndex] = useState(0);
  const [slideIndex, setSlideIndex] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [muted, setMuted] = useState(true);
  const [userPaused, setUserPaused] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [announcement, setAnnouncement] = useState("");

  const feedRef = useRef<HTMLDivElement>(null);
  const tracks = useRef(new Map<string, HTMLDivElement>());
  const videos = useRef(new Map<string, HTMLVideoElement>());
  const productTarget = useRef<{ index: number; until: number } | null>(null);
  const slideTarget = useRef<{ index: number; until: number } | null>(null);
  const requestRef = useRef<AbortController | null>(null);
  /** Filter result announced together with the new position (one message, not two racing ones). */
  const filterNotice = useRef<string | null>(null);

  const complete = items.length >= total;
  const positions = items.length + (complete && items.length > 0 ? 1 : 0); // + end-of-feed screen
  const current = items[index];
  const slides = current?.slides ?? [];
  const currentSlide = slides[slideIndex];
  const behavior: ScrollBehavior = reducedMotion ? "auto" : "smooth";

  const resetPlayback = () => {
    setUserPaused(false);
    setPlaying(false);
  };

  const goToProduct = useCallback(
    (target: number) => {
      const next = clamp(target, 0, Math.max(positions - 1, 0));
      if (next === index) return;
      setIndex(next);
      setSlideIndex(0);
      resetPlayback();
      const feed = feedRef.current;
      if (feed) {
        productTarget.current = { index: next, until: Date.now() + SCROLL_SETTLE_MS };
        feed.scrollTo?.({ top: next * feed.clientHeight, behavior });
      }
    },
    [behavior, index, positions],
  );

  const goToSlide = useCallback(
    (target: number) => {
      if (!current) return;
      const next = clamp(target, 0, current.slides.length - 1);
      if (next === slideIndex) return;
      setSlideIndex(next);
      resetPlayback();
      const track = tracks.current.get(current.id);
      if (track) {
        slideTarget.current = { index: next, until: Date.now() + SCROLL_SETTLE_MS };
        track.scrollTo?.({ left: next * track.clientWidth, behavior });
      }
    },
    [behavior, current, slideIndex],
  );

  // Changing product always starts it from the first slide.
  useEffect(() => {
    for (const track of tracks.current.values()) track.scrollLeft = 0;
  }, [index]);

  useEffect(() => {
    const position = describePosition(current, index, total, slideIndex);
    const notice = filterNotice.current;
    filterNotice.current = null;
    setAnnouncement(notice ? (current ? `${notice} ${position}` : notice) : position);
  }, [current, index, total, slideIndex]);

  // Only the visible video may play; autoplay is muted and skipped with reduced motion.
  const activeVideoKey = currentSlide?.content_type === "video" ? `${current?.id}:${currentSlide.id}` : null;
  useEffect(() => {
    for (const [key, video] of videos.current) {
      if (key !== activeVideoKey) {
        video.pause();
        continue;
      }
      video.muted = muted;
      if (userPaused || reducedMotion) {
        video.pause();
      } else {
        const attempt = video.play() as Promise<void> | undefined;
        attempt?.catch(() => setPlaying(false)); // autoplay blocked: the play button stays available
      }
    }
  }, [activeVideoKey, muted, userPaused, reducedMotion]);

  const fetchPage = useCallback(
    async (category: string | null, offset: number) => {
      requestRef.current?.abort();
      const controller = new AbortController();
      requestRef.current = controller;
      setLoading(true);
      setError(null);
      try {
        return await publicMenuService.feed(restaurant.slug, { categoryId: category, offset }, controller.signal);
      } catch (cause) {
        if (cause instanceof DOMException && cause.name === "AbortError") return null;
        setError(cause instanceof ApiError ? cause.message : "Não foi possível carregar o cardápio.");
        return null;
      } finally {
        if (requestRef.current === controller) {
          requestRef.current = null;
          setLoading(false);
        }
      }
    },
    [restaurant.slug],
  );

  const loadMore = useCallback(async () => {
    const page = await fetchPage(categoryId, items.length);
    if (!page) return;
    setItems((previous) => {
      const seen = new Set(previous.map((item) => item.id));
      return [...previous, ...page.items.filter((item) => !seen.has(item.id))];
    });
    setTotal(page.total);
  }, [categoryId, fetchPage, items.length]);

  useEffect(() => {
    if (!complete && !loading && !error && index >= items.length - PREFETCH_DISTANCE) void loadMore();
  }, [complete, error, index, items.length, loadMore, loading]);

  useEffect(() => () => requestRef.current?.abort(), []);

  const selectCategory = async (next: string | null) => {
    if (next === categoryId) return;
    const page = await fetchPage(next, 0);
    if (!page) return;
    setCategoryId(next);
    setItems(page.items);
    setTotal(page.total);
    setIndex(0);
    setSlideIndex(0);
    resetPlayback();
    productTarget.current = null;
    feedRef.current?.scrollTo?.({ top: 0, behavior: "auto" });
    const name = restaurant.categories.find((category) => category.id === next)?.name ?? "todas as categorias";
    const count = page.total === 1 ? "1 produto" : `${page.total} produtos`;
    filterNotice.current = `Mostrando ${name}: ${count}.`;
    if (page.items.length === 0) setAnnouncement(filterNotice.current);
  };

  const onFeedScroll = (event: UIEvent<HTMLDivElement>) => {
    const feed = event.currentTarget;
    if (feed.clientHeight === 0) return;
    const position = clamp(Math.round(feed.scrollTop / feed.clientHeight), 0, Math.max(positions - 1, 0));
    const target = productTarget.current;
    if (target) {
      if (position !== target.index && Date.now() < target.until) return;
      productTarget.current = null;
    }
    if (position !== index) {
      setIndex(position);
      setSlideIndex(0);
      resetPlayback();
    }
  };

  const onTrackScroll = (event: UIEvent<HTMLDivElement>, itemIndex: number) => {
    if (itemIndex !== index) return;
    const track = event.currentTarget;
    if (track.clientWidth === 0) return;
    const position = clamp(Math.round(track.scrollLeft / track.clientWidth), 0, slides.length - 1);
    const target = slideTarget.current;
    if (target) {
      if (position !== target.index && Date.now() < target.until) return;
      slideTarget.current = null;
    }
    if (position !== slideIndex) {
      setSlideIndex(position);
      resetPlayback();
    }
  };

  const onKeyDown = (event: KeyboardEvent<HTMLDivElement>) => {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    const actions: Record<string, () => void> = {
      ArrowDown: () => goToProduct(index + 1),
      PageDown: () => goToProduct(index + 1),
      ArrowUp: () => goToProduct(index - 1),
      PageUp: () => goToProduct(index - 1),
      Home: () => goToProduct(0),
      End: () => goToProduct(positions - 1),
      ArrowRight: () => goToSlide(slideIndex + 1),
      ArrowLeft: () => goToSlide(slideIndex - 1),
    };
    const action = actions[event.key];
    if (!action) return;
    event.preventDefault();
    action();
  };

  const togglePlay = () => {
    if (!activeVideoKey) return;
    const video = videos.current.get(activeVideoKey);
    if (!video) return;
    if (playing) {
      setUserPaused(true);
      video.pause();
    } else {
      setUserPaused(false);
      const attempt = video.play() as Promise<void> | undefined;
      attempt?.catch(() => setPlaying(false));
    }
  };

  const filterName = restaurant.categories.find((category) => category.id === categoryId)?.name;
  const productTotalLabel = total === 1 ? "1 produto" : `${total} produtos`;
  const onInfoSlide = currentSlide?.content_type === "product_info";
  const infoIndex = current ? infoSlideIndex(current) : -1;

  return (
    <div className="relative mx-auto h-dvh w-full max-w-md overflow-hidden bg-black text-white">
      <LiveRegion message={announcement} />

      <div
        ref={feedRef}
        tabIndex={0}
        role="region"
        aria-roledescription="feed de produtos"
        aria-label={`Cardápio${filterName ? ` (${filterName})` : ""}: ${productTotalLabel}. Use as setas para navegar.`}
        onKeyDown={onKeyDown}
        onScroll={onFeedScroll}
        className="absolute inset-0 snap-y snap-mandatory overflow-y-auto overscroll-y-contain [scrollbar-width:none] focus-visible:outline-offset-[-3px]"
      >
        {items.length === 0 ? (
          <div className="flex h-full flex-col items-center justify-center gap-4 p-8 pt-32 text-center">
            <p className="text-lg font-semibold">
              {loading ? "Carregando produtos…" : "Nenhum produto disponível nesta categoria no momento."}
            </p>
            {categoryId && !loading ? (
              <button
                type="button"
                className="min-h-11 rounded-full bg-white px-5 font-semibold text-black"
                onClick={() => void selectCategory(null)}
              >
                Ver todas as categorias
              </button>
            ) : null}
          </div>
        ) : null}

        {items.map((item, itemIndex) => {
          const active = itemIndex === index;
          const visibleSlide = active ? slideIndex : 0;
          const slide = item.slides[visibleSlide];
          const showCaption = slide?.content_type !== "product_info";
          return (
            <article
              key={item.id}
              aria-label={`${item.product.name}, produto ${itemIndex + 1} de ${total}`}
              inert={!active}
              className="relative h-full snap-start snap-always"
            >
              <div
                ref={(element) => {
                  if (element) tracks.current.set(item.id, element);
                  return () => {
                    tracks.current.delete(item.id);
                  };
                }}
                onScroll={(event) => onTrackScroll(event, itemIndex)}
                className="flex h-full snap-x snap-mandatory overflow-x-auto overscroll-x-contain [scrollbar-width:none]"
              >
                {item.slides.map((itemSlide, position) => {
                  const key = `${item.id}:${itemSlide.id}`;
                  const hidden = !active || position !== visibleSlide;
                  return (
                    <div key={itemSlide.id} inert={hidden} aria-hidden={hidden} className="h-full w-full shrink-0 snap-start snap-always">
                      <SlideRenderer
                        slide={itemSlide}
                        product={item.product}
                        currency={restaurant.currency}
                        priority={itemIndex === 0 && position === 0}
                        infoTone="dark"
                        infoClassName="pt-36 pb-10 pl-14 pr-20"
                        videoRef={(element) => {
                          if (element) videos.current.set(key, element);
                          return () => {
                            videos.current.delete(key);
                          };
                        }}
                        videoProps={{
                          muted: true,
                          controls: false,
                          loop: true,
                          onPlay: () => setPlaying(true),
                          onPause: () => setPlaying(false),
                        }}
                      />
                    </div>
                  );
                })}
              </div>

              {/* Product summary over the media, Reels-style. The info slide shows the full details. */}
              {showCaption ? (
                <div className="pointer-events-none absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/85 via-black/45 to-transparent px-4 pt-24 pr-20 pb-6">
                  {!item.product.is_available ? (
                    <p role="note" className="mb-2 inline-flex rounded-md bg-warning-soft px-2.5 py-1 text-sm font-bold text-warning">
                      <span aria-hidden="true">▲&nbsp;</span>Produto temporariamente indisponível
                    </p>
                  ) : null}
                  <p className="text-sm font-medium text-white/85">{item.category.name}</p>
                  <h2 className="text-2xl leading-tight font-bold [text-shadow:0_1px_3px_rgb(0_0_0/0.6)]">{item.product.name}</h2>
                  <p className="mt-1 text-lg font-bold tabular-nums">
                    <span aria-hidden="true">{formatPrice(item.product.price, restaurant.currency)}</span>
                    <span className="sr-only">Preço: {formatPriceForSpeech(item.product.price, restaurant.currency)}</span>
                  </p>
                  {slide?.caption && slide.content_type !== "text" ? (
                    <p className="mt-1 line-clamp-2 text-sm text-white/90">{slide.caption}</p>
                  ) : (
                    <p className="mt-1 line-clamp-2 text-sm text-white/90">{item.product.description}</p>
                  )}
                </div>
              ) : null}

              {active ? (
                <>
                  <button
                    type="button"
                    aria-label="Tela anterior"
                    disabled={slideIndex === 0}
                    onClick={() => goToSlide(slideIndex - 1)}
                    className={cn(edgeButton, "left-1")}
                  >
                    <ChevronLeft />
                  </button>
                  <button
                    type="button"
                    aria-label="Próxima tela"
                    disabled={slideIndex >= item.slides.length - 1}
                    onClick={() => goToSlide(slideIndex + 1)}
                    className={cn(edgeButton, "right-1")}
                  >
                    <ChevronRight />
                  </button>
                </>
              ) : null}
            </article>
          );
        })}

        {complete && items.length > 0 ? (
          <section
            aria-label="Fim do cardápio"
            inert={index !== items.length}
            className="flex h-full snap-start snap-always flex-col items-center justify-center gap-4 bg-brand p-8 text-center text-on-brand"
          >
            <p className="text-2xl font-bold">Você chegou ao fim do cardápio.</p>
            <p>{filterName ? `Esses foram os produtos de ${filterName}.` : "Esses foram todos os produtos publicados."}</p>
            <button
              type="button"
              onClick={() => goToProduct(0)}
              className="min-h-11 rounded-full bg-brand-accent px-5 font-bold text-on-brand-accent"
            >
              Voltar ao primeiro produto
            </button>
          </section>
        ) : null}

        {!complete && index >= items.length - 1 && items.length > 0 ? (
          <p role="status" className="flex h-24 items-center justify-center text-sm">
            {loading ? "Carregando mais produtos…" : null}
          </p>
        ) : null}
      </div>

      {/* Transparent header over the media, like Reels: only a gradient for legibility. */}
      <header className="pointer-events-none absolute inset-x-0 top-0 bg-gradient-to-b from-black/75 via-black/35 to-transparent pb-8">
        {current ? (
          <div className="flex items-center gap-1 px-3 pt-2" aria-hidden="true">
            {current.slides.map((itemSlide, position) => (
              <span
                key={itemSlide.id}
                className={cn("h-0.5 flex-1 rounded-full", position <= slideIndex ? "bg-white" : "bg-white/35")}
              />
            ))}
          </div>
        ) : null}
        <div className="flex items-center gap-2 px-3 pt-2">
          {restaurant.logo_url ? (
            // eslint-disable-next-line @next/next/no-img-element
            <img src={restaurant.logo_url} alt="" width={32} height={32} className="size-8 rounded-full object-cover ring-1 ring-white/60" />
          ) : null}
          <h1 className="min-w-0 flex-1 truncate text-base font-semibold [text-shadow:0_1px_2px_rgb(0_0_0/0.6)]">
            {restaurant.name}
          </h1>
          {current ? (
            <p className="shrink-0 text-xs font-semibold tabular-nums [text-shadow:0_1px_2px_rgb(0_0_0/0.8)]">
              <span aria-hidden="true">
                {index + 1}/{total} · {slideIndex + 1}/{slides.length}
              </span>
              <span className="sr-only">
                Produto {index + 1} de {total}, {slideLabel(slideIndex, slides.length)}
              </span>
            </p>
          ) : null}
        </div>
        <div className="pointer-events-auto pt-2">
          <CategoryFilter
            categories={restaurant.categories}
            selected={categoryId}
            disabled={loading}
            onSelect={(next) => void selectCategory(next)}
          />
        </div>
        {error ? (
          <div role="alert" className="pointer-events-auto mx-3 mt-1 flex items-center justify-between gap-3 rounded-lg bg-danger px-3 py-1 text-sm text-white">
            <span>{error}</span>
            <button type="button" className="min-h-11 font-semibold underline" onClick={() => setError(null)}>
              Tentar novamente
            </button>
          </div>
        ) : null}
      </header>

      {/* Action column on the right, like Reels. Each icon has a short visible label. */}
      <nav aria-label="Navegação do cardápio" className="absolute right-2 bottom-6 flex flex-col items-center gap-3">
        {activeVideoKey ? (
          <>
            <ActionButton label={playing ? "Pausar" : "Reproduzir"} name={playing ? "Pausar vídeo" : "Reproduzir vídeo"} onClick={togglePlay}>
              {playing ? <PauseIcon /> : <PlayIcon />}
            </ActionButton>
            <ActionButton
              label={muted ? "Som" : "Mudo"}
              name={muted ? "Ativar som" : "Desativar som"}
              onClick={() => setMuted((value) => !value)}
            >
              {muted ? <SoundOffIcon /> : <SoundOnIcon />}
            </ActionButton>
          </>
        ) : null}
        {current && infoIndex >= 0 && !onInfoSlide ? (
          <ActionButton label="Info" name="Ver informações do produto" onClick={() => goToSlide(infoIndex)}>
            <InfoIcon />
          </ActionButton>
        ) : null}
        <ActionButton label="Anterior" name="Produto anterior" disabled={index === 0} onClick={() => goToProduct(index - 1)}>
          <ChevronUp />
        </ActionButton>
        <ActionButton
          label="Próximo"
          name="Próximo produto"
          disabled={positions === 0 || index >= positions - 1}
          onClick={() => goToProduct(index + 1)}
        >
          <ChevronDown />
        </ActionButton>
      </nav>
    </div>
  );
}

const edgeButton =
  "absolute top-1/2 inline-flex size-11 -translate-y-1/2 items-center justify-center rounded-full bg-black/30 text-white disabled:hidden";

interface ActionButtonProps {
  label: string;
  /** Accessible name; always starts with or contains the visible label. */
  name: string;
  onClick: () => void;
  disabled?: boolean;
  children: ReactNode;
}

function ActionButton({ label, name, onClick, disabled = false, children }: ActionButtonProps) {
  return (
    <button
      type="button"
      aria-label={name}
      onClick={onClick}
      disabled={disabled}
      className="flex min-w-11 flex-col items-center gap-0.5 text-white disabled:opacity-35 [text-shadow:0_1px_2px_rgb(0_0_0/0.8)]"
    >
      <span className="inline-flex size-11 items-center justify-center rounded-full bg-black/35 backdrop-blur-sm">{children}</span>
      <span aria-hidden="true" className="text-[11px] font-semibold">
        {label}
      </span>
    </button>
  );
}
