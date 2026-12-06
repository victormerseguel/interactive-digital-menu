import type { ReactNode } from "react";

import { cn } from "@/lib/cn";

type Tone = "error" | "success" | "warning" | "info";

const tones: Record<Tone, { className: string; icon: string; label: string }> = {
  error: { className: "border-danger bg-danger-soft text-danger", icon: "⚠", label: "Erro" },
  success: { className: "border-success bg-success-soft text-success", icon: "✓", label: "Sucesso" },
  warning: { className: "border-warning bg-warning-soft text-warning", icon: "!", label: "Atenção" },
  info: { className: "border-border bg-surface text-ink", icon: "i", label: "Informação" },
};

/** Status message with icon and text label, never relying on color alone. */
export function Alert({ tone = "info", title, children, className }: { tone?: Tone; title?: string; children?: ReactNode; className?: string }) {
  const config = tones[tone];
  return (
    <div
      role={tone === "error" ? "alert" : "status"}
      className={cn("flex gap-3 rounded-lg border-l-4 p-4", config.className, className)}
    >
      <span aria-hidden="true" className="font-bold">
        {config.icon}
      </span>
      <div className="space-y-1">
        <p className="font-semibold">
          <span className="sr-only">{config.label}: </span>
          {title ?? config.label}
        </p>
        {children ? <div className="text-ink">{children}</div> : null}
      </div>
    </div>
  );
}
