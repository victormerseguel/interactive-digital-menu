import Link from "next/link";

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex min-h-dvh flex-col items-center px-4 py-10">
      <Link href="/" className="mb-8 font-semibold text-ink-muted hover:text-ink">
        Cardápio Digital Interativo
      </Link>
      <main className="w-full max-w-md rounded-2xl border border-border bg-surface p-6 shadow-sm sm:p-8">{children}</main>
    </div>
  );
}
