import type { Category, DashboardStats, Page, Product, Restaurant } from "@/types/api";

import { apiFetch } from "./api";

export interface CategoryInput {
  name: string;
  description: string | null;
  is_active?: boolean;
}

export interface ProductInput {
  category_id: string;
  name: string;
  description: string;
  ingredients: string;
  allergens: string;
  additional_info: string | null;
  price: string;
  is_available: boolean;
  is_active: boolean;
}

export interface ProductQuery {
  category_id?: string;
  q?: string;
  offset?: number;
  limit?: number;
}

function query(params: Record<string, string | number | undefined>): string {
  const search = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== "") search.set(key, String(value));
  }
  const text = search.toString();
  return text ? `?${text}` : "";
}

export const restaurantService = {
  get: () => apiFetch<Restaurant>("/restaurant"),
  update: (changes: Partial<Pick<Restaurant, "name" | "description" | "primary_color" | "accent_color" | "currency" | "slug" | "is_active">> & { logo_media_id?: string | null }) =>
    apiFetch<Restaurant>("/restaurant", { method: "PATCH", body: changes }),
  stats: () => apiFetch<DashboardStats>("/restaurant/stats"),
};

export const categoriesService = {
  list: () => apiFetch<Category[]>("/categories"),
  create: (input: CategoryInput) => apiFetch<Category>("/categories", { method: "POST", body: input }),
  update: (id: string, changes: Partial<CategoryInput>) =>
    apiFetch<Category>(`/categories/${id}`, { method: "PATCH", body: changes }),
  reorder: (ids: string[]) => apiFetch<Category[]>("/categories/order", { method: "PUT", body: { ids } }),
  remove: (id: string) => apiFetch<void>(`/categories/${id}`, { method: "DELETE" }),
};

export const productsService = {
  list: (params: ProductQuery = {}) => apiFetch<Page<Product>>(`/products${query({ ...params })}`),
  get: (id: string) => apiFetch<Product>(`/products/${id}`),
  create: (input: ProductInput) => apiFetch<Product>("/products", { method: "POST", body: input }),
  update: (id: string, changes: Partial<ProductInput>) =>
    apiFetch<Product>(`/products/${id}`, { method: "PATCH", body: changes }),
  setAvailability: (id: string, isAvailable: boolean) =>
    apiFetch<Product>(`/products/${id}/availability`, { method: "PATCH", body: { is_available: isAvailable } }),
  remove: (id: string) => apiFetch<void>(`/products/${id}`, { method: "DELETE" }),
};

/** Moves an item one position up or down, returning a new array. */
export function move<T>(items: T[], index: number, direction: -1 | 1): T[] {
  const target = index + direction;
  if (target < 0 || target >= items.length) return items;
  const next = [...items];
  const [item] = next.splice(index, 1);
  next.splice(target, 0, item as T);
  return next;
}
