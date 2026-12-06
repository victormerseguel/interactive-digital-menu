import "../mocks/navigation";

import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { LoginForm, safeNextPath } from "@/features/auth/LoginForm";

import { routerMock, setSearchParams } from "../mocks/navigation";

function jsonResponse(status: number, body: unknown) {
  return new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });
}

describe("LoginForm", () => {
  beforeEach(() => {
    setSearchParams("");
    vi.stubGlobal("fetch", vi.fn());
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.clearAllMocks();
  });

  it("shows field errors without calling the API", async () => {
    render(<LoginForm />);
    await userEvent.click(screen.getByRole("button", { name: "Entrar" }));
    expect(screen.getByText("Informe o email.")).toBeInTheDocument();
    expect(screen.getByLabelText(/Email/)).toHaveAttribute("aria-invalid", "true");
    expect(fetch).not.toHaveBeenCalled();
  });

  it("shows the API error message and keeps the user on the page", async () => {
    vi.mocked(fetch).mockResolvedValue(
      jsonResponse(401, { error: { code: "invalid_credentials", message: "Email ou senha inválidos.", details: [] } }),
    );
    render(<LoginForm />);
    await userEvent.type(screen.getByLabelText(/Email/), "ana@example.com");
    await userEvent.type(screen.getByLabelText(/Senha/), "senha-errada-123");
    await userEvent.click(screen.getByRole("button", { name: "Entrar" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Email ou senha inválidos.");
    expect(routerMock.replace).not.toHaveBeenCalled();
  });

  it("prevents duplicate submissions while loading and redirects on success", async () => {
    let resolve: (value: Response) => void = () => undefined;
    vi.mocked(fetch).mockReturnValue(new Promise<Response>((r) => (resolve = r)));
    render(<LoginForm />);
    await userEvent.type(screen.getByLabelText(/Email/), "ana@example.com");
    await userEvent.type(screen.getByLabelText(/Senha/), "uma-senha-bem-segura");
    await userEvent.click(screen.getByRole("button", { name: "Entrar" }));

    const button = screen.getByRole("button", { name: "Entrando…" });
    expect(button).toBeDisabled();
    expect(button).toHaveAttribute("aria-busy", "true");
    await userEvent.click(button);
    expect(fetch).toHaveBeenCalledTimes(1);

    resolve(jsonResponse(200, {}));
    await waitFor(() => expect(routerMock.replace).toHaveBeenCalledWith("/admin"));
  });

  it("informs when the session expired", () => {
    setSearchParams("expired=1");
    render(<LoginForm />);
    expect(screen.getByRole("status")).toHaveTextContent("Sua sessão terminou");
  });
});

describe("safeNextPath", () => {
  it.each([
    [null, "/admin"],
    ["/admin/products", "/admin/products"],
    ["https://evil.example", "/admin"],
    ["//evil.example", "/admin"],
    ["/admin/../login", "/admin"],
  ])("%s -> %s", (input, expected) => {
    expect(safeNextPath(input)).toBe(expected);
  });
});
