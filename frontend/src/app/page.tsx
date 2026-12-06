import Link from "next/link";

export default function HomePage() {
  return (
    <main className="mx-auto flex min-h-dvh max-w-3xl flex-col justify-center gap-8 px-6 py-16">
      <div className="space-y-4">
        <p className="text-sm font-semibold tracking-wide text-ink-muted uppercase">Cardápio Digital Interativo</p>
        <h1 className="text-4xl font-bold text-balance sm:text-5xl">
          Seu cardápio em fotos e vídeos, navegável como um story.
        </h1>
        <p className="text-lg text-ink-muted">
          Cadastre o seu estabelecimento, publique os produtos com conteúdo audiovisual e compartilhe o cardápio por
          QR Code. Os clientes não precisam criar conta nem instalar aplicativos.
        </p>
      </div>
      <div className="flex flex-wrap gap-3">
        <Link
          href="/register"
          className="inline-flex min-h-11 items-center rounded-lg bg-ink px-5 font-semibold text-white hover:bg-black"
        >
          Cadastrar estabelecimento
        </Link>
        <Link
          href="/login"
          className="inline-flex min-h-11 items-center rounded-lg border border-border bg-surface px-5 font-semibold hover:bg-surface-muted"
        >
          Entrar
        </Link>
      </div>
    </main>
  );
}
