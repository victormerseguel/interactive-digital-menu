"use client";

import { createContext, useContext, useMemo, useState, type ReactNode } from "react";

import type { Permission, Restaurant, Session } from "@/types/api";

interface SessionContextValue {
  session: Session;
  can: (permission: Permission) => boolean;
  setRestaurant: (restaurant: Restaurant) => void;
}

const SessionContext = createContext<SessionContextValue | null>(null);

export function SessionProvider({ initialSession, children }: { initialSession: Session; children: ReactNode }) {
  const [session, setSession] = useState(initialSession);
  const value = useMemo<SessionContextValue>(
    () => ({
      session,
      can: (permission) => session.permissions.includes(permission),
      setRestaurant: (restaurant) => setSession((current) => ({ ...current, restaurant })),
    }),
    [session],
  );
  return <SessionContext.Provider value={value}>{children}</SessionContext.Provider>;
}

export function useSession(): SessionContextValue {
  const value = useContext(SessionContext);
  if (!value) throw new Error("useSession must be used inside SessionProvider");
  return value;
}
