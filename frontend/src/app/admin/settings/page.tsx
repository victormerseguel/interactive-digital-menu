import type { Metadata } from "next";

import { RestaurantSettingsForm } from "@/features/settings/RestaurantSettingsForm";

export const metadata: Metadata = { title: "Configurações" };

export default function SettingsPage() {
  return <RestaurantSettingsForm />;
}
