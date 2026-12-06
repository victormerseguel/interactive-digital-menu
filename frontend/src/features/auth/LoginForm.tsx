"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useRef, useState, type FormEvent } from "react";

import { Alert } from "@/components/ui/Alert";
import { Button } from "@/components/ui/Button";
import { TextField } from "@/components/ui/Field";
import { ApiError } from "@/services/api";
import { authService } from "@/services/auth";

import { validateLogin, type FieldErrors } from "./validation";

/** Only internal admin paths are accepted as post-login destinations (prevents open redirects). */
export function safeNextPath(next: string | null): string {
  return next && /^\/admin(\/[\w\-/]*)?$/.test(next) ? next : "/admin";
}

export function LoginForm() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [errors, setErrors] = useState<FieldErrors<"email" | "password">>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const alertRef = useRef<HTMLDivElement>(null);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (submitting) return;
    const validation = validateLogin({ email, password });
    setErrors(validation);
    setFormError(null);
    if (Object.keys(validation).length > 0) return;

    setSubmitting(true);
    try {
      await authService.login(email.trim(), password);
      router.replace(safeNextPath(searchParams.get("next")));
      router.refresh();
    } catch (error) {
      setFormError(error instanceof ApiError ? error.message : "Não foi possível entrar. Tente novamente.");
      setSubmitting(false);
      requestAnimationFrame(() => alertRef.current?.focus());
    }
  }

  return (
    <form onSubmit={handleSubmit} noValidate className="flex flex-col gap-5" aria-describedby={formError ? "login-error" : undefined}>
      {searchParams.get("expired") ? (
        <Alert tone="info" title="Sua sessão terminou">
          Entre novamente para continuar.
        </Alert>
      ) : null}
      {formError ? (
        <div ref={alertRef} tabIndex={-1} id="login-error">
          <Alert tone="error" title="Não foi possível entrar">
            {formError}
          </Alert>
        </div>
      ) : null}
      <TextField
        label="Email"
        type="email"
        name="email"
        autoComplete="email"
        inputMode="email"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        error={errors.email}
        required
      />
      <TextField
        label="Senha"
        type="password"
        name="password"
        autoComplete="current-password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        error={errors.password}
        required
      />
      <Button type="submit" loading={submitting} loadingText="Entrando…">
        Entrar
      </Button>
      <p className="text-center text-ink-muted">
        Ainda não tem conta?{" "}
        <Link href="/register" className="font-semibold text-ink underline underline-offset-4">
          Cadastre seu estabelecimento
        </Link>
      </p>
    </form>
  );
}
