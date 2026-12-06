import { formatPrice, formatPriceForSpeech } from "@/lib/format";

export interface ProductInfo {
  name: string;
  description: string;
  ingredients: string;
  allergens: string;
  additional_info: string | null;
  price: string;
  is_available: boolean;
}

/** Product details slide. Always reads current product data (never a copy stored in the publication). */
export function ProductInfoCard({ product, currency, headingLevel = 2 }: { product: ProductInfo; currency: string; headingLevel?: 2 | 3 }) {
  const Heading = `h${headingLevel}` as const;
  return (
    <div className="flex h-full flex-col gap-4 overflow-y-auto bg-surface p-5 text-ink">
      <div>
        <Heading className="text-2xl font-bold">{product.name}</Heading>
        <p className="mt-1 text-2xl font-bold tabular-nums">
          <span aria-hidden="true">{formatPrice(product.price, currency)}</span>
          <span className="sr-only">Preço: {formatPriceForSpeech(product.price, currency)}</span>
        </p>
      </div>
      {!product.is_available ? (
        <p role="note" className="flex items-start gap-2 rounded-lg border-2 border-warning bg-warning-soft p-3 font-semibold text-warning">
          <span aria-hidden="true">▲</span>
          <span>Produto temporariamente indisponível</span>
        </p>
      ) : null}
      {product.description ? <p>{product.description}</p> : null}
      <dl className="space-y-3">
        <div>
          <dt className="font-semibold">Ingredientes</dt>
          <dd className="text-ink-muted">{product.ingredients}</dd>
        </div>
        <div>
          <dt className="font-semibold">Alergênicos</dt>
          <dd className="text-ink-muted">{product.allergens}</dd>
        </div>
        {product.additional_info ? (
          <div>
            <dt className="font-semibold">Informações adicionais</dt>
            <dd className="text-ink-muted">{product.additional_info}</dd>
          </div>
        ) : null}
      </dl>
    </div>
  );
}
