"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useRef, useState, type FormEvent } from "react";

import { Alert } from "@/components/ui/Alert";
import { Button } from "@/components/ui/Button";
import { TextField } from "@/components/ui/Field";
import { slugify } from "@/lib/slug";
import { ApiError } from "@/services/api";
import { authService } from "@/services/auth";

import { PASSWORD_MIN_LENGTH, validateRegister, type FieldErrors, type RegisterValues } from "./validation";

const initialValues: RegisterValues = {
  restaurantName: "",
  slug: "",
  ownerName: "",
  email: "",
  password: "",
  passwordConfirmation: "",
};

const apiFieldMap: Record<string, keyof RegisterValues> = {
  "restaurant.name": "restaurantName",
  "restaurant.slug": "slug",
  "owner.name": "ownerName",
  "owner.email": "email",
  "owner.password": "password",
};

export function RegisterForm() {
  const router = useRouter();
  const [values, setValues] = useState(initialValues);
  const [slugEdited, setSlugEdited] = useState(false);
  const [errors, setErrors] = useState<FieldErrors<keyof RegisterValues>>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const alertRef = useRef<HTMLDivElement>(null);

  function update<K extends keyof RegisterValues>(key: K, value: RegisterValues[K]) {
    setValues((current) => {
      const next = { ...current, [key]: value };
      if (key === "restaurantName" && !slugEdited) next.slug = slugify(value);
      return next;
    });
  }

  function focusFirstError(fieldErrors: FieldErrors<keyof RegisterValues>) {
    const first = Object.keys(initialValues).find((key) => fieldErrors[key as keyof RegisterValues]);
    if (first) document.querySelector<HTMLInputElement>(`[name="${first}"]`)?.focus();
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (submitting) return;
    const validation = validateRegister(values);
    setErrors(validation);
    setFormError(null);
    if (Object.keys(validation).length > 0) {
      focusFirstError(validation);
      return;
    }

    setSubmitting(true);
    try {
      await authService.register({
        restaurant: { name: values.restaurantName.trim(), slug: values.slug.trim() },
        owner: { name: values.ownerName.trim(), email: values.email.trim(), password: values.password },
      });
      router.replace("/admin?welcome=1");
      router.refresh();
    } catch (error) {
      if (error instanceof ApiError) {
        const fieldErrors: FieldErrors<keyof RegisterValues> = {};
        for (const detail of error.details) {
          const key = apiFieldMap[detail.field];
          if (key) fieldErrors[key] = detail.message;
        }
        if (error.code === "slug_taken") fieldErrors.slug = error.message;
        if (error.code === "email_unavailable") fieldErrors.email = error.message;
        setErrors(fieldErrors);
        setFormError(Object.keys(fieldErrors).length ? "Corrija os campos destacados." : error.message);
      } else {
        setFormError("Não foi possível concluir o cadastro. Tente novamente.");
      }
      setSubmitting(false);
      requestAnimationFrame(() => alertRef.current?.focus());
    }
  }

  return (
    <form onSubmit={handleSubmit} noValidate className="flex flex-col gap-6">
      {formError ? (
        <div ref={alertRef} tabIndex={-1}>
          <Alert tone="error" title="Não foi possível concluir o cadastro">
            {formError}
          </Alert>
        </div>
      ) : null}

      <fieldset className="flex flex-col gap-4">
        <legend className="mb-2 text-lg font-semibold">Estabelecimento</legend>
        <TextField
          label="Nome do estabelecimento"
          name="restaurantName"
          autoComplete="organization"
          value={values.restaurantName}
          onChange={(e) => update("restaurantName", e.target.value)}
          error={errors.restaurantName}
          maxLength={120}
          required
        />
        <TextField
          label="Endereço do cardápio"
          name="slug"
          value={values.slug}
          onChange={(e) => {
            setSlugEdited(true);
            update("slug", e.target.value.toLowerCase());
          }}
          error={errors.slug}
          hint={
            <>
              O cardápio ficará em <strong>/m/{values.slug || "seu-endereco"}</strong>. Use letras minúsculas, números e
              hífens.
            </>
          }
          maxLength={60}
          autoCapitalize="none"
          spellCheck={false}
          required
        />
      </fieldset>

      <fieldset className="flex flex-col gap-4">
        <legend className="mb-2 text-lg font-semibold">Proprietário</legend>
        <TextField
          label="Seu nome"
          name="ownerName"
          autoComplete="name"
          value={values.ownerName}
          onChange={(e) => update("ownerName", e.target.value)}
          error={errors.ownerName}
          maxLength={120}
          required
        />
        <TextField
          label="Email"
          name="email"
          type="email"
          autoComplete="email"
          inputMode="email"
          value={values.email}
          onChange={(e) => update("email", e.target.value)}
          error={errors.email}
          required
        />
        <TextField
          label="Senha"
          name="password"
          type="password"
          autoComplete="new-password"
          value={values.password}
          onChange={(e) => update("password", e.target.value)}
          error={errors.password}
          hint={`Mínimo de ${PASSWORD_MIN_LENGTH} caracteres. Frases longas são mais seguras e fáceis de lembrar.`}
          required
        />
        <TextField
          label="Confirme a senha"
          name="passwordConfirmation"
          type="password"
          autoComplete="new-password"
          value={values.passwordConfirmation}
          onChange={(e) => update("passwordConfirmation", e.target.value)}
          error={errors.passwordConfirmation}
          required
        />
      </fieldset>

      <Button type="submit" loading={submitting} loadingText="Cadastrando…">
        Cadastrar estabelecimento
      </Button>
      <p className="text-center text-ink-muted">
        Já tem conta?{" "}
        <Link href="/login" className="font-semibold text-ink underline underline-offset-4">
          Entrar
        </Link>
      </p>
    </form>
  );
}
