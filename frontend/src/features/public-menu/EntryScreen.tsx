import type { PublicRestaurant } from "@/types/api";

interface Props {
  restaurant: PublicRestaurant;
  onStart: () => void;
}

/** First screen of the public menu: explains the experience before the full-screen feed. */
export function EntryScreen({ restaurant, onStart }: Props) {
  return (
    <main className="mx-auto flex min-h-dvh w-full max-w-md flex-col justify-between bg-brand px-6 py-10 text-on-brand">
      <div className="flex items-center gap-3">
        {restaurant.logo_url ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img src={restaurant.logo_url} alt="" width={56} height={56} className="size-14 rounded-full bg-white/10 object-cover" />
        ) : null}
        <p className="text-lg font-semibold">{restaurant.name}</p>
      </div>

      <div className="space-y-4">
        <h1 className="text-4xl leading-tight font-bold text-balance">Descubra novos sabores</h1>
        <p className="text-xl font-medium">Um cardápio diferente</p>
        <p className="text-base opacity-90">
          Veja os produtos em fotos e vídeos, como em um story. Deslize para cima para trocar de produto e para o lado
          para ver mais telas, ou use os botões e as setas do teclado.
        </p>
      </div>

      <div className="space-y-4">
        <button
          type="button"
          onClick={onStart}
          className="inline-flex min-h-12 w-full items-center justify-center rounded-xl bg-brand-accent px-6 text-lg font-bold text-on-brand-accent"
        >
          Explorar cardápio
        </button>
        <p className="text-center text-sm font-medium">Sem cadastro ou instalação</p>
        {restaurant.description ? <p className="text-center text-xs opacity-85">{restaurant.description}</p> : null}
      </div>
    </main>
  );
}
