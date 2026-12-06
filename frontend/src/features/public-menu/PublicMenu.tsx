"use client";

import { useState } from "react";

import { brandThemeStyle } from "@/lib/theme";
import type { Page, PublicFeedItem, PublicRestaurant } from "@/types/api";

import { EntryScreen } from "./EntryScreen";
import { MenuFeed } from "./MenuFeed";

interface Props {
  restaurant: PublicRestaurant;
  initialPage: Page<PublicFeedItem>;
}

export function PublicMenu({ restaurant, initialPage }: Props) {
  const [started, setStarted] = useState(false);
  return (
    <div
      className="min-h-dvh bg-black"
      style={brandThemeStyle({ primaryColor: restaurant.primary_color, accentColor: restaurant.accent_color })}
    >
      {started ? (
        <MenuFeed restaurant={restaurant} initialPage={initialPage} />
      ) : (
        <EntryScreen restaurant={restaurant} onStart={() => setStarted(true)} />
      )}
    </div>
  );
}
