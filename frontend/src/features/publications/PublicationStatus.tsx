import { StatusBadge } from "@/components/ui/StatusBadge";
import type { Publication } from "@/types/api";

/** Explains whether the publication is visible to consumers and, if not, why. */
export function PublicationStatus({ publication }: { publication: Publication }) {
  if (!publication.is_active) return <StatusBadge tone="neutral">Inativa</StatusBadge>;
  if (publication.is_public) return <StatusBadge tone="success">Visível no cardápio</StatusBadge>;
  const reason = !publication.product.is_active
    ? "produto inativo"
    : !publication.product.category_active
      ? "categoria inativa"
      : "estabelecimento inativo";
  return <StatusBadge tone="warning">{`Ativa, oculta: ${reason}`}</StatusBadge>;
}
