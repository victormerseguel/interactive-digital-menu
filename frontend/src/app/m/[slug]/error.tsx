"use client";

export default function MenuError({ reset }: { error: Error; reset: () => void }) {
  return (
    <main className="mx-auto flex min-h-dvh max-w-md flex-col items-center justify-center gap-4 px-6 text-center">
      <h1 className="text-2xl font-bold">Não foi possível carregar o cardápio</h1>
      <p className="text-ink-muted">Verifique sua conexão e tente novamente.</p>
      <button type="button" onClick={reset} className="min-h-11 rounded-lg bg-ink px-5 font-semibold text-white">
        Tentar novamente
      </button>
    </main>
  );
}
