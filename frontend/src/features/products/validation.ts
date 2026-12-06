import { normalizePriceInput } from "@/lib/format";

export interface ProductFormValues {
  categoryId: string;
  name: string;
  description: string;
  ingredients: string;
  allergens: string;
  additionalInfo: string;
  price: string;
  isAvailable: boolean;
  isActive: boolean;
}

export type ProductFormErrors = Partial<Record<keyof ProductFormValues, string>>;

const LIMITS = { name: 120, description: 500, ingredients: 1000, allergens: 500, additionalInfo: 1000 } as const;

export function validateProduct(values: ProductFormValues): ProductFormErrors {
  const errors: ProductFormErrors = {};
  if (!values.categoryId) errors.categoryId = "Selecione a categoria.";
  const required: Array<[keyof typeof LIMITS, string]> = [
    ["name", "Informe o nome do produto."],
    ["description", "Informe uma descrição curta."],
    ["ingredients", "Informe os ingredientes."],
    ["allergens", "Informe os alergênicos. Se não houver, escreva “Sem alergênicos declarados”."],
  ];
  for (const [field, message] of required) {
    if (!values[field].trim()) errors[field] = message;
  }
  for (const [field, max] of Object.entries(LIMITS) as Array<[keyof typeof LIMITS, number]>) {
    if (!errors[field] && values[field].trim().length > max) errors[field] = `Use no máximo ${max} caracteres.`;
  }
  if (!values.price.trim()) errors.price = "Informe o preço.";
  else if (normalizePriceInput(values.price) === null)
    errors.price = "Informe um valor válido, maior ou igual a zero, com até duas casas decimais (ex.: 12,90).";
  return errors;
}
