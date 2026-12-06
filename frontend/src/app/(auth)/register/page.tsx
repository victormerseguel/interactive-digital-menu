import type { Metadata } from "next";

import { RegisterForm } from "@/features/auth/RegisterForm";

export const metadata: Metadata = { title: "Cadastrar estabelecimento" };

export default function RegisterPage() {
  return (
    <>
      <h1 className="mb-2 text-2xl font-bold">Cadastre seu estabelecimento</h1>
      <p className="mb-6 text-ink-muted">Crie o cardápio digital e a conta de proprietário em um único passo.</p>
      <RegisterForm />
    </>
  );
}
