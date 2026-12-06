import type { CSSProperties } from "react";

import { isHexColor, readableTextColor } from "./color";

export const DEFAULT_PRIMARY = "#1f2937";
export const DEFAULT_ACCENT = "#d97706";

export interface BrandColors {
  primaryColor?: string | null;
  accentColor?: string | null;
}

/**
 * Builds CSS custom properties for a restaurant's visual identity.
 * Foreground colors are computed so text always reaches the best available contrast.
 */
export function brandThemeStyle({ primaryColor, accentColor }: BrandColors): CSSProperties {
  const primary = primaryColor && isHexColor(primaryColor) ? primaryColor : DEFAULT_PRIMARY;
  const accent = accentColor && isHexColor(accentColor) ? accentColor : DEFAULT_ACCENT;
  return {
    "--brand-primary": primary,
    "--brand-on-primary": readableTextColor(primary),
    "--brand-accent": accent,
    "--brand-on-accent": readableTextColor(accent),
  } as CSSProperties;
}
