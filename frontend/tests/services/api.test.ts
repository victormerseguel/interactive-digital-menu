import { afterEach, describe, expect, it, vi } from "vitest";

import { ApiError, apiFetch } from "@/services/api";

describe("apiFetch", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    document.cookie = "idm_csrf=; max-age=0";
  });

  it("sends the CSRF cookie in the header for unsafe methods only", async () => {
    document.cookie = "idm_csrf=token-123";
    const fetchMock = vi.fn().mockImplementation(() => Promise.resolve(new Response("{}", { status: 200 })));
    vi.stubGlobal("fetch", fetchMock);

    await apiFetch("/restaurant", { method: "PATCH", body: { name: "X" } });
    await apiFetch("/restaurant");

    const patchHeaders = fetchMock.mock.calls[0]?.[1]?.headers as Record<string, string>;
    const getHeaders = fetchMock.mock.calls[1]?.[1]?.headers as Record<string, string>;
    expect(patchHeaders["X-CSRF-Token"]).toBe("token-123");
    expect(getHeaders["X-CSRF-Token"]).toBeUndefined();
    expect(fetchMock.mock.calls[0]?.[0]).toBe("/api/v1/restaurant");
  });

  it("throws ApiError with field details", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(
          JSON.stringify({
            error: { code: "validation_error", message: "Verifique", details: [{ field: "owner.email", message: "Inválido" }] },
          }),
          { status: 422 },
        ),
      ),
    );
    const error = await apiFetch("/auth/register", { method: "POST", body: {} }).catch((e: unknown) => e);
    expect(error).toBeInstanceOf(ApiError);
    expect((error as ApiError).status).toBe(422);
    expect((error as ApiError).fieldErrors()).toMatchObject({ "owner.email": "Inválido", email: "Inválido" });
  });

  it("reports network failures with a friendly message", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
    await expect(apiFetch("/auth/me")).rejects.toMatchObject({ code: "network_error", status: 0 });
  });
});
