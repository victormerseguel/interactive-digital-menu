"use client";

import { useSearchParams } from "next/navigation";

import { Alert } from "@/components/ui/Alert";

import { useSession } from "./SessionContext";

export function DashboardView() {
  const { session } = useSession();
  const welcome = useSearchParams().get("welcome");
  const { restaurant } = session;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold sm:text-3xl">Olá, {session.user.name.split(" ")[0]}</h1>
      {welcome ? (
        <Alert tone="success" title="Estabelecimento cadastrado">
          Agora cadastre categorias e produtos e crie as publicações do seu cardápio.
        </Alert>
      ) : null}
      <section aria-labelledby="restaurant-heading" className="rounded-xl border border-border bg-surface p-5">
        <h2 id="restaurant-heading" className="text-lg font-semibold">
          {restaurant.name}
        </h2>
        <dl className="mt-3 grid gap-3 sm:grid-cols-3">
          <div>
            <dt className="text-sm text-ink-muted">Endereço público</dt>
            <dd className="font-medium">/m/{restaurant.slug}</dd>
          </div>
          <div>
            <dt className="text-sm text-ink-muted">Moeda</dt>
            <dd className="font-medium">{restaurant.currency}</dd>
          </div>
          <div>
            <dt className="text-sm text-ink-muted">Situação</dt>
            <dd className="font-medium">{restaurant.is_active ? "Ativo — cardápio público disponível" : "Inativo — cardápio público indisponível"}</dd>
          </div>
        </dl>
      </section>
    </div>
  );
}
