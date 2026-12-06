import { RESERVED_SLUGS, SLUG_PATTERN } from "@/lib/slug";

export const PASSWORD_MIN_LENGTH = 12;
const EMAIL_PATTERN = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;

export type FieldErrors<K extends string> = Partial<Record<K, string>>;

export interface RegisterValues {
  restaurantName: string;
  slug: string;
  ownerName: string;
  email: string;
  password: string;
  passwordConfirmation: string;
}

export function validateEmail(email: string): string | undefined {
  if (!email.trim()) return "Informe o email.";
  if (!EMAIL_PATTERN.test(email.trim())) return "Informe um email válido, por exemplo nome@dominio.com.";
  return undefined;
}

export function validateSlug(slug: string): string | undefined {
  const value = slug.trim();
  if (value.length < 3 || value.length > 60) return "O endereço deve ter entre 3 e 60 caracteres.";
  if (!SLUG_PATTERN.test(value)) return "Use apenas letras minúsculas sem acento, números e hífens.";
  if (RESERVED_SLUGS.has(value)) return "Este endereço é reservado. Escolha outro.";
  return undefined;
}

export function validatePassword(password: string): string | undefined {
  if (password.length < PASSWORD_MIN_LENGTH) return `A senha deve ter pelo menos ${PASSWORD_MIN_LENGTH} caracteres.`;
  if (password.length > 128) return "A senha deve ter no máximo 128 caracteres.";
  if (!password.trim()) return "A senha não pode conter apenas espaços.";
  return undefined;
}

export function validateRegister(values: RegisterValues): FieldErrors<keyof RegisterValues> {
  const errors: FieldErrors<keyof RegisterValues> = {};
  if (!values.restaurantName.trim()) errors.restaurantName = "Informe o nome do estabelecimento.";
  const slugError = validateSlug(values.slug);
  if (slugError) errors.slug = slugError;
  if (!values.ownerName.trim()) errors.ownerName = "Informe o seu nome.";
  const emailError = validateEmail(values.email);
  if (emailError) errors.email = emailError;
  const passwordError = validatePassword(values.password);
  if (passwordError) errors.password = passwordError;
  else if (values.password !== values.passwordConfirmation)
    errors.passwordConfirmation = "As senhas não coincidem.";
  return errors;
}

export function validateLogin(values: { email: string; password: string }): FieldErrors<"email" | "password"> {
  const errors: FieldErrors<"email" | "password"> = {};
  const emailError = validateEmail(values.email);
  if (emailError) errors.email = emailError;
  if (!values.password) errors.password = "Informe a senha.";
  return errors;
}
