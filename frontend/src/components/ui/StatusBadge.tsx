import { cn } from "@/lib/cn";

type Tone = "success" | "warning" | "neutral" | "danger";

const tones: Record<Tone, string> = {
  success: "bg-success-soft text-success border-success/30",
  warning: "bg-warning-soft text-warning border-warning/30",
  danger: "bg-danger-soft text-danger border-danger/30",
  neutral: "bg-surface-muted text-ink-muted border-border",
};

const icons: Record<Tone, string> = { success: "●", warning: "▲", danger: "■", neutral: "○" };

/** Status shown with text and a distinct shape, never color alone. */
export function StatusBadge({ tone, children }: { tone: Tone; children: string }) {
  return (
    <span className={cn("inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-sm font-medium", tones[tone])}>
      <span aria-hidden="true" className="text-xs">
        {icons[tone]}
      </span>
      {children}
    </span>
  );
}
