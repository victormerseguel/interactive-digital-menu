"use client";

interface ReorderButtonsProps {
  itemLabel: string;
  isFirst: boolean;
  isLast: boolean;
  disabled?: boolean;
  onMove: (direction: -1 | 1) => void;
}

/** Accessible alternative to drag and drop: explicit up/down buttons. */
export function ReorderButtons({ itemLabel, isFirst, isLast, disabled, onMove }: ReorderButtonsProps) {
  const base =
    "inline-flex size-11 items-center justify-center rounded-lg border border-border bg-surface hover:bg-surface-muted disabled:cursor-not-allowed disabled:opacity-40";
  return (
    <div className="flex gap-1">
      <button type="button" className={base} onClick={() => onMove(-1)} disabled={disabled || isFirst} aria-label={`Mover ${itemLabel} para cima`}>
        <span aria-hidden="true">↑</span>
      </button>
      <button type="button" className={base} onClick={() => onMove(1)} disabled={disabled || isLast} aria-label={`Mover ${itemLabel} para baixo`}>
        <span aria-hidden="true">↓</span>
      </button>
    </div>
  );
}
