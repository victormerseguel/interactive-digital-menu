import type { Permission } from "@/types/api";

export interface NavItem {
  href: string;
  label: string;
  permission: Permission;
  exact?: boolean;
}

export const NAV_ITEMS: NavItem[] = [
  { href: "/admin", label: "Painel", permission: "view_dashboard", exact: true },
];

export function isActive(pathname: string, item: NavItem): boolean {
  return item.exact ? pathname === item.href : pathname === item.href || pathname.startsWith(`${item.href}/`);
}
