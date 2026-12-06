import { Spinner } from "./Button";

export function LoadingState({ label = "Carregando…" }: { label?: string }) {
  return (
    <div className="flex justify-center p-10 text-ink-muted">
      <Spinner label={label} />
    </div>
  );
}
