import { cn } from "@/lib/cn";
import type { PublicCategory } from "@/types/api";

interface Props {
  categories: PublicCategory[];
  selected: string | null;
  disabled?: boolean;
  onSelect: (categoryId: string | null) => void;
}

/** Category chips (RF10). Toggle buttons expose the current choice through aria-pressed. */
export function CategoryFilter({ categories, selected, disabled = false, onSelect }: Props) {
  if (categories.length === 0) return null;
  const options: { id: string | null; name: string }[] = [{ id: null, name: "Todas" }, ...categories];
  return (
    <nav aria-label="Filtrar por categoria">
      <ul className="flex gap-2 overflow-x-auto px-3 pb-2 [scrollbar-width:none]">
        {options.map((option) => {
          const active = option.id === selected;
          return (
            <li key={option.id ?? "all"} className="shrink-0">
              <button
                type="button"
                aria-pressed={active}
                disabled={disabled}
                onClick={() => onSelect(option.id)}
                className={cn(
                  "min-h-11 rounded-full border px-4 text-sm font-semibold backdrop-blur-sm disabled:opacity-60",
                  active ? "border-white bg-white text-black" : "border-white/60 bg-black/25 text-white",
                )}
              >
                {option.name}
              </button>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}
