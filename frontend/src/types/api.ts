/** Contracts of the REST API (/api/v1). Prices travel as decimal strings. */

export type Role = "owner" | "manager" | "editor";

export type Permission =
  | "view_dashboard"
  | "edit_restaurant"
  | "administer_restaurant"
  | "manage_users"
  | "manage_categories"
  | "manage_products"
  | "change_availability"
  | "upload_media"
  | "delete_media"
  | "manage_publications"
  | "publish_publications"
  | "delete_publications";

export interface Restaurant {
  id: string;
  name: string;
  slug: string;
  description: string | null;
  logo_url: string | null;
  primary_color: string | null;
  accent_color: string | null;
  currency: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface User {
  id: string;
  name: string;
  email: string;
  role: Role;
  is_active: boolean;
  created_at: string;
}

export interface Session {
  user: User;
  restaurant: Restaurant;
  permissions: Permission[];
  expires_at: string | null;
}

export interface ApiErrorDetail {
  field: string;
  message: string;
}

export interface ApiErrorBody {
  error: { code: string; message: string; details: ApiErrorDetail[] };
}

export interface Category {
  id: string;
  name: string;
  description: string | null;
  display_order: number;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Product {
  id: string;
  category_id: string;
  category: { id: string; name: string; is_active: boolean } | null;
  name: string;
  description: string;
  ingredients: string;
  allergens: string;
  additional_info: string | null;
  price: string;
  is_available: boolean;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Page<T> {
  items: T[];
  total: number;
  offset: number;
  limit: number;
}

export interface DashboardStats {
  categories: number;
  active_categories: number;
  products: number;
  active_products: number;
  unavailable_products: number;
  publications: number;
  active_publications: number;
}

export type MediaKind = "image" | "video";

export interface MediaAsset {
  id: string;
  url: string;
  kind: MediaKind;
  mime_type: string;
  size_bytes: number;
  width: number | null;
  height: number | null;
  original_name: string | null;
  in_use: boolean;
  created_at: string;
}

export type ContentType = "image" | "video" | "text" | "product_info";

export interface Slide {
  id: string;
  content_type: ContentType;
  media_id: string | null;
  media_url: string | null;
  mime_type: string | null;
  poster_id: string | null;
  poster_url: string | null;
  alt_text: string | null;
  caption: string | null;
  display_order: number;
}

export interface PublicationProduct {
  id: string;
  name: string;
  description: string;
  ingredients: string;
  allergens: string;
  additional_info: string | null;
  price: string;
  is_available: boolean;
  is_active: boolean;
  category_id: string;
  category_name: string;
  category_active: boolean;
}

export interface Publication {
  id: string;
  product: PublicationProduct;
  display_order: number;
  is_active: boolean;
  is_public: boolean;
  slides: Slide[];
  created_at: string;
  updated_at: string;
}

/* Public menu (no session): only fields meant for visitors. */
export interface PublicCategory {
  id: string;
  name: string;
}

export interface PublicRestaurant {
  name: string;
  slug: string;
  description: string | null;
  logo_url: string | null;
  primary_color: string | null;
  accent_color: string | null;
  currency: string;
  categories: PublicCategory[];
}

export interface PublicProduct {
  id: string;
  name: string;
  description: string;
  ingredients: string;
  allergens: string;
  additional_info: string | null;
  price: string;
  is_available: boolean;
}

export interface PublicSlide {
  id: string;
  content_type: ContentType;
  media_url: string | null;
  mime_type: string | null;
  poster_url: string | null;
  alt_text: string | null;
  caption: string | null;
}

export interface PublicFeedItem {
  id: string;
  product: PublicProduct;
  category: PublicCategory;
  slides: PublicSlide[];
}
