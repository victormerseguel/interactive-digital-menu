import type { Metadata } from "next";
import { redirect } from "next/navigation";

import { AdminShell } from "@/features/admin/AdminShell";
import { SessionProvider } from "@/features/admin/SessionContext";
import { ServerApiError, serverFetch } from "@/lib/server-api";
import type { Session } from "@/types/api";

export const metadata: Metadata = { title: { default: "Painel", template: "%s · Área administrativa" } };

async function loadSession(): Promise<Session | null> {
  try {
    return await serverFetch<Session>("/auth/me", { forwardCookies: true });
  } catch (error) {
    if (error instanceof ServerApiError && error.status === 401) return null;
    throw error;
  }
}

export default async function AdminLayout({ children }: { children: React.ReactNode }) {
  const session = await loadSession();
  if (!session) redirect("/login?expired=1");
  return (
    <SessionProvider initialSession={session}>
      <AdminShell>{children}</AdminShell>
    </SessionProvider>
  );
}
