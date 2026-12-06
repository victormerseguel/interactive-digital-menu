"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";

import { Alert } from "@/components/ui/Alert";
import { Button } from "@/components/ui/Button";
import { CheckboxField, SelectField, TextAreaField, TextField } from "@/components/ui/Field";
import { useSession } from "@/features/admin/SessionContext";
import { normalizePriceInput } from "@/lib/format";
import { ApiError } from "@/services/api";
import { productsService, type ProductInput } from "@/services/catalog";
import type { Category, Product } from "@/types/api";

import { validateProduct, type ProductFormErrors, type ProductFormValues } from "./validation";

const apiFields: Record<string, keyof ProductFormValues> = {
  category_id: "categoryId",
  additional_info: "additionalInfo",
  is_available: "isAvailable",
  is_active: "isActive",
};

function toValues(product?: Product, categories: Category[] = []): ProductFormValues {
  return {
    categoryId: product?.category_id ?? (categories.length === 1 ? (categories[0]?.id ?? "") : ""),
    name: product?.name ?? "",
    description: product?.description ?? "",
    ingredients: product?.ingredients ?? "",
    allergens: product?.allergens ?? "",
    additionalInfo: product?.additional_info ?? "",
    price: product ? product.price.replace(".", ",") : "",
    isAvailable: product?.is_available ?? true,
    isActive: product?.is_active ?? true,
  };
}

export function ProductForm({ product, categories }: { product?: Product; categories: Category[] }) {
  const router = useRouter();
  const { session } = useSession();
  const [values, setValues] = useState(() => toValues(product, categories));
  const [errors, setErrors] = useState<ProductFormErrors>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  function set<K extends keyof ProductFormValues>(key: K, value: ProductFormValues[K]) {
    setValues((current) => ({ ...current, [key]: value }));
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (submitting) return;
    const validation = validateProduct(values);
    setErrors(validation);
    setFormError(null);
    const firstInvalid = Object.keys(validation)[0];
    if (firstInvalid) {
      document.querySelector<HTMLElement>(`[name="${firstInvalid}"]`)?.focus();
      return;
    }
    const payload: ProductInput = {
      category_id: values.categoryId,
      name: values.name.trim(),
      description: values.description.trim(),
      ingredients: values.ingredients.trim(),
      allergens: values.allergens.trim(),
      additional_info: values.additionalInfo.trim() || null,
      price: normalizePriceInput(values.price) ?? values.price,
      is_available: values.isAvailable,
      is_active: values.isActive,
    };
    setSubmitting(true);
    try {
      if (product) await productsService.update(product.id, payload);
      else await productsService.create(payload);
      router.push("/admin/products");
      router.refresh();
    } catch (err) {
      if (err instanceof ApiError) {
        const fieldErrors: ProductFormErrors = {};
        for (const detail of err.details) {
          const key = (apiFields[detail.field] ?? detail.field) as keyof ProductFormValues;
          fieldErrors[key] = detail.message;
        }
        setErrors(fieldErrors);
        setFormError(err.message);
      } else {
        setFormError("Não foi possível salvar o produto.");
      }
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} noValidate className="grid max-w-3xl gap-6">
      {formError ? (
        <Alert tone="error" title="Não foi possível salvar">
          {formError}
        </Alert>
      ) : null}
      <div className="grid gap-4 sm:grid-cols-2">
        <TextField label="Nome" name="name" value={values.name} maxLength={120} onChange={(e) => set("name", e.target.value)} error={errors.name} required />
        <SelectField label="Categoria" name="categoryId" value={values.categoryId} onChange={(e) => set("categoryId", e.target.value)} error={errors.categoryId} required>
          <option value="">Selecione…</option>
          {categories.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
              {c.is_active ? "" : " (inativa)"}
            </option>
          ))}
        </SelectField>
      </div>
      <TextAreaField
        label="Descrição curta"
        name="description"
        value={values.description}
        maxLength={500}
        rows={2}
        hint="Aparece sobre a foto ou o vídeo no cardápio. Prefira uma ou duas frases."
        onChange={(e) => set("description", e.target.value)}
        error={errors.description}
        required
      />
      <TextAreaField label="Ingredientes" name="ingredients" value={values.ingredients} maxLength={1000} rows={3} onChange={(e) => set("ingredients", e.target.value)} error={errors.ingredients} required />
      <TextAreaField
        label="Alergênicos"
        name="allergens"
        value={values.allergens}
        maxLength={500}
        rows={2}
        hint="Informação de responsabilidade do estabelecimento. O sistema não identifica alergênicos automaticamente."
        onChange={(e) => set("allergens", e.target.value)}
        error={errors.allergens}
        required
      />
      <TextAreaField label="Informações adicionais (opcional)" name="additionalInfo" value={values.additionalInfo} maxLength={1000} rows={2} onChange={(e) => set("additionalInfo", e.target.value)} error={errors.additionalInfo} />
      <TextField
        label={`Preço (${session.restaurant.currency})`}
        name="price"
        inputMode="decimal"
        value={values.price}
        placeholder="0,00"
        onChange={(e) => set("price", e.target.value)}
        error={errors.price}
        className="max-w-48"
        required
      />
      <div className="grid gap-4 sm:grid-cols-2">
        <CheckboxField label="Disponível" hint="Indisponíveis continuam visíveis com aviso." checked={values.isAvailable} onChange={(e) => set("isAvailable", e.target.checked)} />
        <CheckboxField label="Ativo" hint="Produtos inativos não aparecem no cardápio público." checked={values.isActive} onChange={(e) => set("isActive", e.target.checked)} />
      </div>
      <div className="flex flex-wrap gap-3">
        <Button type="submit" loading={submitting} loadingText="Salvando…">
          {product ? "Salvar alterações" : "Cadastrar produto"}
        </Button>
        <Link href="/admin/products" className="inline-flex min-h-11 items-center rounded-lg border border-border bg-surface px-4 font-semibold hover:bg-surface-muted">
          Cancelar
        </Link>
      </div>
    </form>
  );
}
