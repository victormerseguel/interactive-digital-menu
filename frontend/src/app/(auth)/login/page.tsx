import type { Metadata } from "next";
import { Suspense } from "react";

import { LoginForm } from "@/features/auth/LoginForm";

export const metadata: Metadata = { title: "Entrar" };

export default function LoginPage() {
  return (
    <>
      <h1 className="mb-6 text-2xl font-bold">Entrar na área administrativa</h1>
      <Suspense>
        <LoginForm />
      </Suspense>
    </>
  );
}
