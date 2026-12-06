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
