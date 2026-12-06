"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";

import { Alert } from "@/components/ui/Alert";
import { LoadingState } from "@/components/ui/LoadingState";
import { useAsync } from "@/hooks/useAsync";
import { restaurantService } from "@/services/catalog";

import { useSession } from "./SessionContext";

function StatCard({ label, value, detail, href }: { label: string; value: number; detail?: string; href?: string }) {
  const content = (
    <>
      <dt className="text-sm font-medium text-ink-muted">{label}</dt>
      <dd className="mt-1 text-3xl font-bold tabular-nums">{value}</dd>
      {detail ? <dd className="mt-1 text-sm text-ink-muted">{detail}</dd> : null}
    </>
  );
  return (
    <div className="rounded-xl border border-border bg-surface p-5">
      {href ? (
        <Link href={href} className="block rounded focus-visible:outline-offset-4">
          <dl>{content}</dl>
        </Link>
      ) : (
        <dl>{content}</dl>
      )}
    </div>
  );
}

export function DashboardView() {
  const { session } = useSession();
  const welcome = useSearchParams().get("welcome");
  const stats = useAsync(() => restaurantService.stats());
  const { restaurant } = session;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold sm:text-3xl">Olá, {session.user.name.split(" ")[0]}</h1>
      {welcome ? (
        <Alert tone="success" title="Estabelecimento cadastrado">
          Agora cadastre categorias e produtos e crie as publicações do seu cardápio.
        </Alert>
      ) : null}
      {!restaurant.is_active ? (
        <Alert tone="warning" title="Cardápio público desativado">
          O endereço público não exibe o cardápio enquanto o estabelecimento estiver inativo.
        </Alert>
      ) : null}

      <section aria-labelledby="stats-heading">
        <h2 id="stats-heading" className="mb-3 text-lg font-semibold">
          Resumo do cardápio
        </h2>
        {stats.loading && !stats.data ? <LoadingState /> : null}
        {stats.error ? <Alert tone="error" title="Erro ao carregar">{stats.error}</Alert> : null}
        {stats.data ? (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard label="Categorias" value={stats.data.categories} detail={`${stats.data.active_categories} ativas`} href="/admin/categories" />
            <StatCard label="Produtos" value={stats.data.products} detail={`${stats.data.active_products} ativos`} href="/admin/products" />
            <StatCard label="Produtos indisponíveis" value={stats.data.unavailable_products} detail="Visíveis com aviso" />
            <StatCard label="Publicações" value={stats.data.publications} detail={`${stats.data.active_publications} ativas`} href="/admin/publications" />
          </div>
        ) : null}
      </section>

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
