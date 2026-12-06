"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useState, type ReactNode } from "react";

import { Button } from "@/components/ui/Button";
import { cn } from "@/lib/cn";
import { authService } from "@/services/auth";

import { NAV_ITEMS, isActive } from "./navigation";
import { useSession } from "./SessionContext";

const ROLE_LABELS = { owner: "Proprietário", manager: "Gerente", editor: "Editor" } as const;

export function AdminShell({ children }: { children: ReactNode }) {
  const { session, can } = useSession();
  const pathname = usePathname();
  const router = useRouter();
  const [menuOpen, setMenuOpen] = useState(false);
  const [loggingOut, setLoggingOut] = useState(false);

  async function handleLogout() {
    setLoggingOut(true);
    try {
      await authService.logout();
    } finally {
      router.replace("/login");
      router.refresh();
    }
  }

  const items = NAV_ITEMS.filter((item) => can(item.permission));

  return (
    <div className="min-h-dvh lg:grid lg:grid-cols-[16rem_1fr]">
      <a
        href="#conteudo"
        className="sr-only z-50 rounded bg-surface px-4 py-2 focus:not-sr-only focus:absolute focus:top-2 focus:left-2"
      >
        Pular para o conteúdo
      </a>
      <aside
        className={cn(
          "border-r border-border bg-surface lg:sticky lg:top-0 lg:block lg:h-dvh",
          menuOpen ? "block" : "hidden",
        )}
        id="admin-sidebar"
      >
        <div className="flex h-full flex-col gap-6 p-4">
          <div className="hidden lg:block">
            <p className="text-xs font-semibold tracking-wide text-ink-muted uppercase">Estabelecimento</p>
            <p className="text-lg font-bold">{session.restaurant.name}</p>
          </div>
          <nav aria-label="Navegação administrativa">
            <ul className="flex flex-col gap-1">
              {items.map((item) => {
                const active = isActive(pathname, item);
                return (
                  <li key={item.href}>
                    <Link
                      href={item.href}
                      aria-current={active ? "page" : undefined}
                      onClick={() => setMenuOpen(false)}
                      className={cn(
                        "flex min-h-11 items-center rounded-lg px-3 font-medium",
                        active ? "bg-ink text-white" : "text-ink hover:bg-surface-muted",
                      )}
                    >
                      {item.label}
                    </Link>
                  </li>
                );
              })}
            </ul>
          </nav>
          <div className="mt-auto space-y-3 border-t border-border pt-4">
            <div>
              <p className="font-medium">{session.user.name}</p>
              <p className="text-sm text-ink-muted">{ROLE_LABELS[session.user.role]}</p>
            </div>
            <Button variant="secondary" className="w-full" onClick={handleLogout} loading={loggingOut} loadingText="Saindo…">
              Sair
            </Button>
          </div>
        </div>
      </aside>

      <div className="flex min-w-0 flex-col">
        <header className="sticky top-0 z-10 flex items-center justify-between gap-3 border-b border-border bg-surface/95 px-4 py-3 backdrop-blur">
          <div className="flex items-center gap-3">
            <button
              type="button"
              className="inline-flex size-11 items-center justify-center rounded-lg border border-border lg:hidden"
              aria-expanded={menuOpen}
              aria-controls="admin-sidebar"
              onClick={() => setMenuOpen((open) => !open)}
            >
              <span aria-hidden="true">☰</span>
              <span className="sr-only">{menuOpen ? "Fechar menu" : "Abrir menu"}</span>
            </button>
            <p className="font-semibold lg:hidden">{session.restaurant.name}</p>
          </div>
          <Link
            href={`/m/${session.restaurant.slug}`}
            target="_blank"
            rel="noopener"
            className="inline-flex min-h-11 items-center rounded-lg px-3 font-medium underline underline-offset-4 hover:bg-surface-muted"
          >
            Ver cardápio público<span className="sr-only"> (abre em nova aba)</span>
          </Link>
        </header>
        <main id="conteudo" tabIndex={-1} className="mx-auto w-full max-w-6xl flex-1 px-4 py-6 sm:px-6 lg:py-8">
          {children}
        </main>
      </div>
    </div>
  );
}
