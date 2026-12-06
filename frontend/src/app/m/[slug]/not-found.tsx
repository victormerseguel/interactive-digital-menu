export default function MenuNotFound() {
  return (
    <main className="mx-auto flex min-h-dvh max-w-md flex-col items-center justify-center gap-4 px-6 text-center">
      <h1 className="text-2xl font-bold">Cardápio não encontrado</h1>
      <p className="text-ink-muted">
        Cardápio não encontrado ou indisponível no momento. Confira o endereço ou o QR Code com o estabelecimento.
      </p>
    </main>
  );
}
