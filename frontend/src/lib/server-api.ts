import "server-only";

import { cookies } from "next/headers";

const BACKEND_URL = process.env.BACKEND_URL ?? "http://localhost:8000";

export class ServerApiError extends Error {
  constructor(readonly status: number) {
    super(`Backend responded with ${status}`);
  }
}

/** Server-side call to the backend, forwarding the visitor's cookies (session). */
export async function serverFetch<T>(path: string, init: { forwardCookies?: boolean; revalidate?: number } = {}): Promise<T> {
  const headers: Record<string, string> = { Accept: "application/json" };
  if (init.forwardCookies) {
    const cookieHeader = (await cookies()).toString();
    if (cookieHeader) headers.Cookie = cookieHeader;
  }
  const response = await fetch(`${BACKEND_URL}/api/v1${path}`, {
    headers,
    cache: init.revalidate === undefined ? "no-store" : undefined,
    next: init.revalidate === undefined ? undefined : { revalidate: init.revalidate },
  });
  if (!response.ok) throw new ServerApiError(response.status);
  return (await response.json()) as T;
}
