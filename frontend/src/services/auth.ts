import type { Session } from "@/types/api";

import { apiFetch } from "./api";

export interface RegisterInput {
  restaurant: { name: string; slug: string };
  owner: { name: string; email: string; password: string };
}

export const authService = {
  register: (input: RegisterInput) => apiFetch<Session>("/auth/register", { method: "POST", body: input }),
  login: (email: string, password: string) =>
    apiFetch<Session>("/auth/login", { method: "POST", body: { email, password } }),
  logout: () => apiFetch<void>("/auth/logout", { method: "POST" }),
  me: () => apiFetch<Session>("/auth/me"),
};
