import type { ReactNode } from "react";

export function EmptyState({ title, description, action }: { title: string; description?: string; action?: ReactNode }) {
  return (
    <div className="flex flex-col items-center gap-3 rounded-xl border border-dashed border-border bg-surface p-10 text-center">
      <p className="text-lg font-semibold">{title}</p>
      {description ? <p className="max-w-md text-ink-muted">{description}</p> : null}
      {action}
    </div>
  );
}
