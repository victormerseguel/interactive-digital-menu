import { render } from "@testing-library/react";
import type { ReactElement } from "react";

import { SessionProvider } from "@/features/admin/SessionContext";
import type { Permission, Role, Session } from "@/types/api";

const PERMISSIONS: Record<Role, Permission[]> = {
  owner: [
    "view_dashboard", "edit_restaurant", "administer_restaurant", "manage_users", "manage_categories", "manage_products",
    "change_availability", "upload_media", "delete_media", "manage_publications", "publish_publications", "delete_publications",
  ],
  manager: [
    "view_dashboard", "edit_restaurant", "manage_categories", "manage_products", "change_availability", "upload_media",
    "delete_media", "manage_publications", "publish_publications", "delete_publications",
  ],
  editor: ["view_dashboard", "change_availability", "upload_media", "manage_publications", "publish_publications"],
};

export function makeSession(role: Role = "owner"): Session {
  return {
    user: { id: "u1", name: "Ana Souza", email: "ana@example.com", role, is_active: true, created_at: "2026-12-06T00:00:00Z" },
    restaurant: {
      id: "r1", name: "Mangaba", slug: "mangaba", description: null, logo_url: null, primary_color: "#1f4d3a",
      accent_color: "#d4a017", currency: "EUR", is_active: true, created_at: "2026-12-06T00:00:00Z", updated_at: "2026-12-06T00:00:00Z",
    },
    permissions: PERMISSIONS[role],
    expires_at: null,
  };
}

export function renderWithSession(ui: ReactElement, role: Role = "owner") {
  return render(<SessionProvider initialSession={makeSession(role)}>{ui}</SessionProvider>);
}

export function json(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });
}
