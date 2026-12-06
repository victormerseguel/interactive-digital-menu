import type { Permission } from "@/types/api";

export interface NavItem {
  href: string;
  label: string;
  permission: Permission;
  exact?: boolean;
}

export const NAV_ITEMS: NavItem[] = [
  { href: "/admin", label: "Painel", permission: "view_dashboard", exact: true },
  { href: "/admin/categories", label: "Categorias", permission: "view_dashboard" },
  { href: "/admin/products", label: "Produtos", permission: "view_dashboard" },
  { href: "/admin/publications", label: "Publicações", permission: "view_dashboard" },
  { href: "/admin/media", label: "Mídias", permission: "view_dashboard" },
  { href: "/admin/qr-code", label: "QR Code", permission: "view_dashboard" },
  { href: "/admin/settings", label: "Configurações", permission: "edit_restaurant" },
];

export function isActive(pathname: string, item: NavItem): boolean {
  return item.exact ? pathname === item.href : pathname === item.href || pathname.startsWith(`${item.href}/`);
}
