"use client";

import { useState, type FormEvent } from "react";

import { Alert } from "@/components/ui/Alert";
import { Button } from "@/components/ui/Button";
import { CheckboxField, SelectField, TextAreaField, TextField } from "@/components/ui/Field";
import { PageHeader } from "@/components/ui/PageHeader";
import { useSession } from "@/features/admin/SessionContext";
import { MediaPicker, MediaThumb } from "@/features/media/MediaPicker";
import { validateSlug } from "@/features/auth/validation";
import { contrastRatio, isHexColor, readableTextColor } from "@/lib/color";
import { brandThemeStyle } from "@/lib/theme";
import { ApiError } from "@/services/api";
import { restaurantService } from "@/services/catalog";

const CURRENCIES = ["EUR", "BRL", "USD", "GBP", "CHF"];

function ColorField({ label, value, onChange, error }: { label: string; value: string; onChange: (v: string) => void; error?: string }) {
  const id = label.toLowerCase().replace(/\W+/g, "-");
  const valid = isHexColor(value);
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="font-medium">
        {label}
      </label>
      <div className="flex items-center gap-3">
        <input
          type="color"
          aria-label={`${label} (seletor)`}
          value={valid ? value : "#000000"}
          onChange={(e) => onChange(e.target.value)}
          className="size-11 shrink-0 cursor-pointer rounded-lg border border-border bg-surface p-1"
        />
        <input
          id={id}
          value={value}
          onChange={(e) => onChange(e.target.value)}
          placeholder="#1f4d3a"
          maxLength={7}
          aria-invalid={error ? true : undefined}
          aria-describedby={error ? `${id}-error` : `${id}-hint`}
          className="min-h-11 w-32 rounded-lg border border-border bg-surface px-3 font-mono"
        />
      </div>
      {error ? (
        <p id={`${id}-error`} className="text-sm font-medium text-danger">
          ⚠ {error}
        </p>
      ) : (
        <p id={`${id}-hint`} className="text-sm text-ink-muted">
          {valid ? `Contraste com o texto: ${contrastRatio(value, readableTextColor(value)).toFixed(1)}:1` : "Formato #RRGGBB."}
        </p>
      )}
    </div>
  );
}

export function RestaurantSettingsForm() {
  const { session, can, setRestaurant } = useSession();
  const restaurant = session.restaurant;
  const isOwner = can("administer_restaurant");
  const [values, setValues] = useState({
    name: restaurant.name,
    description: restaurant.description ?? "",
    primaryColor: restaurant.primary_color ?? "",
    accentColor: restaurant.accent_color ?? "",
    currency: restaurant.currency,
    slug: restaurant.slug,
    isActive: restaurant.is_active,
  });
  const [logo, setLogo] = useState<{ id: string | null; url: string } | null>(
    restaurant.logo_url ? { id: null, url: restaurant.logo_url } : null,
  );
  const [logoChanged, setLogoChanged] = useState(false);
  const [pickingLogo, setPickingLogo] = useState(false);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [status, setStatus] = useState<{ tone: "success" | "error"; text: string } | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (submitting) return;
    const nextErrors: Record<string, string> = {};
    if (!values.name.trim()) nextErrors.name = "Informe o nome do estabelecimento.";
    if (values.primaryColor && !isHexColor(values.primaryColor)) nextErrors.primary_color = "Use o formato #RRGGBB.";
    if (values.accentColor && !isHexColor(values.accentColor)) nextErrors.accent_color = "Use o formato #RRGGBB.";
    if (isOwner) {
      const slugError = validateSlug(values.slug);
      if (slugError) nextErrors.slug = slugError;
    }
    setErrors(nextErrors);
    setStatus(null);
    if (Object.keys(nextErrors).length) return;

    setSubmitting(true);
    try {
      const updated = await restaurantService.update({
        name: values.name.trim(),
        description: values.description.trim() || null,
        primary_color: values.primaryColor || null,
        accent_color: values.accentColor || null,
        currency: values.currency,
        ...(logoChanged ? { logo_media_id: logo?.id ?? null } : {}),
        ...(isOwner ? { slug: values.slug.trim(), is_active: values.isActive } : {}),
      });
      setRestaurant(updated);
      setLogoChanged(false);
      setStatus({ tone: "success", text: "Configurações salvas." });
    } catch (err) {
      if (err instanceof ApiError) {
        setErrors(err.fieldErrors());
        setStatus({ tone: "error", text: err.message });
      } else {
        setStatus({ tone: "error", text: "Não foi possível salvar." });
      }
    } finally {
      setSubmitting(false);
    }
  }

  const preview = brandThemeStyle({ primaryColor: values.primaryColor, accentColor: values.accentColor });

  return (
    <div>
      <PageHeader title="Configurações do estabelecimento" description="Dados e identidade visual usados no cardápio público." />
      {status ? (
        <Alert tone={status.tone} title={status.tone === "success" ? "Pronto" : "Não foi possível salvar"} className="mb-4">
          {status.text}
        </Alert>
      ) : null}
      <form onSubmit={handleSubmit} noValidate className="grid gap-6 lg:grid-cols-[1fr_18rem]">
        <div className="grid gap-5">
          <TextField label="Nome" value={values.name} maxLength={120} onChange={(e) => setValues({ ...values, name: e.target.value })} error={errors.name} required />
          <TextAreaField label="Descrição (opcional)" value={values.description} maxLength={1000} rows={3} onChange={(e) => setValues({ ...values, description: e.target.value })} error={errors.description} />
          <div className="grid gap-5 sm:grid-cols-2">
            <ColorField label="Cor principal" value={values.primaryColor} onChange={(v) => setValues({ ...values, primaryColor: v })} error={errors.primary_color} />
            <ColorField label="Cor de destaque" value={values.accentColor} onChange={(v) => setValues({ ...values, accentColor: v })} error={errors.accent_color} />
          </div>
          <div className="grid gap-2">
            <p className="font-medium">Logotipo (opcional)</p>
            <div className="flex flex-wrap items-center gap-3">
              {logo ? (
                <span className="block size-20 overflow-hidden rounded-lg border border-border bg-surface-muted">
                  <MediaThumb asset={{ url: logo.url, kind: "image" }} className="object-contain" />
                </span>
              ) : null}
              <Button variant="secondary" onClick={() => setPickingLogo(true)}>
                {logo ? "Trocar logotipo" : "Escolher logotipo"}
              </Button>
              {logo ? (
                <Button
                  variant="ghost"
                  onClick={() => {
                    setLogo(null);
                    setLogoChanged(true);
                  }}
                >
                  Remover logotipo
                </Button>
              ) : null}
            </div>
            {errors.logo_media_id ? <p className="text-sm font-medium text-danger">⚠ {errors.logo_media_id}</p> : null}
          </div>
          <MediaPicker
            open={pickingLogo}
            kind="image"
            selectedId={logo?.id}
            title="Escolher logotipo"
            onClose={() => setPickingLogo(false)}
            onSelect={(asset) => {
              setLogo({ id: asset.id, url: asset.url });
              setLogoChanged(true);
              setPickingLogo(false);
            }}
          />
          <SelectField label="Moeda" value={values.currency} onChange={(e) => setValues({ ...values, currency: e.target.value })} className="max-w-48">
            {CURRENCIES.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </SelectField>
          {isOwner ? (
            <fieldset className="grid gap-4 rounded-xl border border-warning/40 bg-warning-soft p-4">
              <legend className="px-1 font-semibold text-warning">Opções do proprietário</legend>
              <TextField
                label="Endereço do cardápio"
                value={values.slug}
                onChange={(e) => setValues({ ...values, slug: e.target.value.toLowerCase() })}
                error={errors.slug}
                hint="Alterar o endereço invalida QR Codes já impressos."
                maxLength={60}
                autoCapitalize="none"
                spellCheck={false}
              />
              <CheckboxField
                label="Cardápio público ativo"
                hint="Quando desativado, o endereço público informa que o cardápio não está disponível."
                checked={values.isActive}
                onChange={(e) => setValues({ ...values, isActive: e.target.checked })}
              />
            </fieldset>
          ) : null}
          <div>
            <Button type="submit" loading={submitting} loadingText="Salvando…">
              Salvar configurações
            </Button>
          </div>
        </div>
        <aside aria-label="Pré-visualização da identidade visual" style={preview} className="h-fit overflow-hidden rounded-xl border border-border">
          <div className="bg-brand p-5 text-on-brand">
            <p className="text-sm opacity-90">Pré-visualização</p>
            <p className="text-xl font-bold">{values.name || "Seu estabelecimento"}</p>
          </div>
          <div className="space-y-3 bg-surface p-5">
            <p className="text-ink-muted">Botão principal do cardápio:</p>
            <span className="inline-flex min-h-11 items-center rounded-full bg-brand-accent px-5 font-semibold text-on-brand-accent">
              Explorar cardápio
            </span>
          </div>
        </aside>
      </form>
    </div>
  );
}
