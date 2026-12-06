import type { Ref } from "react";

import type { Slide } from "@/types/api";

import { ProductInfoCard, type ProductInfo } from "./ProductInfoCard";

interface Props {
  slide: Pick<Slide, "content_type" | "media_url" | "mime_type" | "poster_url" | "alt_text" | "caption">;
  product: ProductInfo;
  currency: string;
  /** Appearance of the product details slide. */
  infoTone?: "light" | "dark";
  infoClassName?: string;
  /** Eager loading for the first visible slide (LCP); lazy otherwise. */
  priority?: boolean;
  videoRef?: Ref<HTMLVideoElement>;
  videoProps?: {
    autoPlay?: boolean;
    muted?: boolean;
    controls?: boolean;
    loop?: boolean;
    onPlay?: () => void;
    onPause?: () => void;
  };
}

/** Presentational rendering of one slide, shared by the admin preview and the public feed. */
export function SlideRenderer({
  slide,
  product,
  currency,
  priority = false,
  videoRef,
  videoProps,
  infoTone,
  infoClassName,
}: Props) {
  if (slide.content_type === "product_info") {
    return <ProductInfoCard product={product} currency={currency} tone={infoTone} className={infoClassName} />;
  }
  if (slide.content_type === "text") {
    return (
      <div className="flex h-full items-center justify-center bg-brand p-8 text-center text-on-brand">
        <p className="text-2xl leading-snug font-semibold whitespace-pre-line">{slide.caption}</p>
      </div>
    );
  }
  const caption = slide.caption ? (
    <p className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/85 to-transparent p-4 pt-10 text-lg font-medium text-white">
      {slide.caption}
    </p>
  ) : null;
  if (slide.content_type === "image") {
    return (
      <figure className="relative h-full bg-black">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img
          src={slide.media_url ?? ""}
          alt={slide.alt_text ?? ""}
          loading={priority ? "eager" : "lazy"}
          fetchPriority={priority ? "high" : "auto"}
          decoding="async"
          className="size-full object-cover"
        />
        {caption}
      </figure>
    );
  }
  return (
    <figure className="relative h-full bg-black">
      <video
        ref={videoRef}
        poster={slide.poster_url ?? undefined}
        preload={priority ? "metadata" : "none"}
        playsInline
        aria-label={slide.alt_text ?? undefined}
        className="size-full object-cover"
        muted={videoProps?.muted ?? true}
        autoPlay={videoProps?.autoPlay ?? false}
        controls={videoProps?.controls ?? true}
        loop={videoProps?.loop ?? false}
        onPlay={videoProps?.onPlay}
        onPause={videoProps?.onPause}
      >
        <source src={slide.media_url ?? ""} type={slide.mime_type ?? undefined} />
      </video>
      {caption}
    </figure>
  );
}
