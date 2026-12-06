"use client";

import { useState, type FormEvent } from "react";

import { Button } from "@/components/ui/Button";
import { SelectField, TextAreaField } from "@/components/ui/Field";
import { MediaPicker, MediaThumb } from "@/features/media/MediaPicker";
import { ApiError } from "@/services/api";
import { CONTENT_TYPE_LABELS, type SlideInput } from "@/services/publications";
import type { ContentType, MediaKind, Slide } from "@/types/api";

export const ALT_TEXT_MAX = 300;
export const CAPTION_MAX = 600;

interface MediaRef {
  id: string;
  url: string;
  kind: MediaKind;
}

export interface SlideFormValues {
  contentType: ContentType;
  media: MediaRef | null;
  poster: MediaRef | null;
  altText: string;
  caption: string;
}

export function slideToValues(slide: Slide): SlideFormValues {
  const kind: MediaKind = slide.content_type === "video" ? "video" : "image";
  return {
    contentType: slide.content_type,
    media: slide.media_id && slide.media_url ? { id: slide.media_id, url: slide.media_url, kind } : null,
    poster: slide.poster_id && slide.poster_url ? { id: slide.poster_id, url: slide.poster_url, kind: "image" } : null,
    altText: slide.alt_text ?? "",
    caption: slide.caption ?? "",
  };
}

export function validateSlide(values: SlideFormValues): Record<string, string> {
  const errors: Record<string, string> = {};
  const isMedia = values.contentType === "image" || values.contentType === "video";
  if (isMedia && !values.media) errors.media_id = values.contentType === "image" ? "Selecione uma imagem." : "Selecione um vídeo.";
  if (isMedia && !values.altText.trim())
    errors.alt_text = "Descreva o conteúdo da mídia para pessoas que não podem vê-la (texto alternativo).";
  if (values.contentType === "text" && !values.caption.trim()) errors.caption = "Informe o texto desta tela.";
  if (values.altText.length > ALT_TEXT_MAX) errors.alt_text = `Use no máximo ${ALT_TEXT_MAX} caracteres.`;
  if (values.caption.length > CAPTION_MAX) errors.caption = `Use no máximo ${CAPTION_MAX} caracteres.`;
  return errors;
}

export function valuesToInput(values: SlideFormValues): SlideInput {
  const isMedia = values.contentType === "image" || values.contentType === "video";
  return {
    content_type: values.contentType,
    media_id: isMedia ? (values.media?.id ?? null) : null,
    poster_id: values.contentType === "video" ? (values.poster?.id ?? null) : null,
    alt_text: isMedia ? values.altText.trim() || null : null,
    caption: values.caption.trim() || null,
  };
}

export function valuesToChanges(values: SlideFormValues): Omit<SlideInput, "content_type"> {
  const { media_id, poster_id, alt_text, caption } = valuesToInput(values);
  return { media_id, poster_id, alt_text, caption };
}

interface Props {
  initial?: SlideFormValues;
  /** When editing, the content type is fixed. */
  lockType?: boolean;
  allowProductInfo?: boolean;
  submitLabel: string;
  onSubmit: (values: SlideFormValues) => Promise<void>;
  onCancel?: () => void;
}

const EMPTY: SlideFormValues = { contentType: "image", media: null, poster: null, altText: "", caption: "" };

export function SlideForm({ initial = EMPTY, lockType, allowProductInfo = true, submitLabel, onSubmit, onCancel }: Props) {
  const [values, setValues] = useState(initial);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [picker, setPicker] = useState<"media" | "poster" | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const isMedia = values.contentType === "image" || values.contentType === "video";
  const mediaKind: MediaKind = values.contentType === "video" ? "video" : "image";

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (submitting) return;
    const found = validateSlide(values);
    setErrors(found);
    setFormError(null);
    if (Object.keys(found).length) return;
    setSubmitting(true);
    try {
      await onSubmit(values);
      if (!onCancel) setValues({ ...EMPTY, contentType: values.contentType });
    } catch (err) {
      if (err instanceof ApiError) {
        setErrors(err.fieldErrors());
        setFormError(err.message);
      } else {
        setFormError("Não foi possível salvar a tela.");
      }
    } finally {
      setSubmitting(false);
    }
  }

  const types = (Object.keys(CONTENT_TYPE_LABELS) as ContentType[]).filter((t) => allowProductInfo || t !== "product_info");

  return (
    <form onSubmit={handleSubmit} noValidate className="grid gap-4">
      {lockType ? null : (
        <SelectField
          label="Tipo de tela"
          value={values.contentType}
          onChange={(e) => {
            setValues({ ...EMPTY, contentType: e.target.value as ContentType });
            setErrors({});
          }}
        >
          {types.map((t) => (
            <option key={t} value={t}>
              {CONTENT_TYPE_LABELS[t]}
            </option>
          ))}
        </SelectField>
      )}

      {values.contentType === "product_info" ? (
        <p className="rounded-lg bg-surface-muted p-3 text-ink-muted">
          Esta tela exibe automaticamente o nome, o preço, os ingredientes, os alergênicos e a disponibilidade atuais do produto.
        </p>
      ) : null}

      {isMedia ? (
        <div className="grid gap-2">
          <p className="font-medium">
            {mediaKind === "image" ? "Imagem" : "Vídeo"} <span className="text-danger" aria-hidden="true">*</span>
          </p>
          <div className="flex flex-wrap items-center gap-3">
            {values.media ? (
              <span className="block size-20 overflow-hidden rounded-lg border border-border">
                <MediaThumb asset={values.media} />
              </span>
            ) : null}
            <Button variant="secondary" onClick={() => setPicker("media")} aria-describedby={errors.media_id ? "slide-media-error" : undefined}>
              {values.media ? "Trocar" : "Escolher"} {mediaKind === "image" ? "imagem" : "vídeo"}
            </Button>
          </div>
          {errors.media_id ? (
            <p id="slide-media-error" className="text-sm font-medium text-danger">
              ⚠ {errors.media_id}
            </p>
          ) : null}
        </div>
      ) : null}

      {values.contentType === "video" ? (
        <div className="grid gap-2">
          <p className="font-medium">Imagem de capa (opcional)</p>
          <div className="flex flex-wrap items-center gap-3">
            {values.poster ? (
              <span className="block size-20 overflow-hidden rounded-lg border border-border">
                <MediaThumb asset={values.poster} />
              </span>
            ) : null}
            <Button variant="secondary" onClick={() => setPicker("poster")}>
              {values.poster ? "Trocar capa" : "Escolher capa"}
            </Button>
            {values.poster ? (
              <Button variant="ghost" onClick={() => setValues({ ...values, poster: null })}>
                Remover capa
              </Button>
            ) : null}
          </div>
          {errors.poster_id ? <p className="text-sm font-medium text-danger">⚠ {errors.poster_id}</p> : null}
        </div>
      ) : null}

      {isMedia ? (
        <TextAreaField
          label="Texto alternativo"
          required
          rows={2}
          maxLength={ALT_TEXT_MAX}
          value={values.altText}
          onChange={(e) => setValues({ ...values, altText: e.target.value })}
          error={errors.alt_text}
          hint="Descreva o que aparece na mídia, por exemplo: “Hambúrguer com cheddar derretido sobre tábua de madeira”."
        />
      ) : null}

      {values.contentType !== "product_info" ? (
        <TextAreaField
          label={values.contentType === "text" ? "Texto da tela" : "Legenda (opcional)"}
          required={values.contentType === "text"}
          rows={3}
          maxLength={CAPTION_MAX}
          value={values.caption}
          onChange={(e) => setValues({ ...values, caption: e.target.value })}
          error={errors.caption}
        />
      ) : null}

      {formError ? (
        <p role="alert" className="font-medium text-danger">
          ⚠ {formError}
        </p>
      ) : null}

      <div className="flex flex-wrap gap-2">
        <Button type="submit" loading={submitting} loadingText="Salvando…">
          {submitLabel}
        </Button>
        {onCancel ? (
          <Button variant="secondary" onClick={onCancel}>
            Cancelar
          </Button>
        ) : null}
      </div>

      <MediaPicker
        open={picker !== null}
        kind={picker === "poster" ? "image" : mediaKind}
        selectedId={picker === "poster" ? values.poster?.id : values.media?.id}
        title={picker === "poster" ? "Escolher imagem de capa" : mediaKind === "image" ? "Escolher imagem" : "Escolher vídeo"}
        onClose={() => setPicker(null)}
        onSelect={(asset) => {
          const ref = { id: asset.id, url: asset.url, kind: asset.kind };
          setValues((v) => (picker === "poster" ? { ...v, poster: ref } : { ...v, media: ref }));
          setPicker(null);
        }}
      />
    </form>
  );
}
