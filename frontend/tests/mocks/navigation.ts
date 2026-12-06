import { vi } from "vitest";

export const routerMock = {
  push: vi.fn(),
  replace: vi.fn(),
  refresh: vi.fn(),
  back: vi.fn(),
  prefetch: vi.fn(),
};

export let searchParams = new URLSearchParams();
export let pathname = "/admin";

export function setSearchParams(value: string) {
  searchParams = new URLSearchParams(value);
}

export function setPathname(value: string) {
  pathname = value;
}

vi.mock("next/navigation", () => ({
  useRouter: () => routerMock,
  useSearchParams: () => searchParams,
  usePathname: () => pathname,
  redirect: vi.fn(),
  notFound: vi.fn(),
}));
