interface CspOptions {
  nonce: string;
  isDev: boolean;
  /** Origin that serves public media (object storage / CDN), e.g. http://localhost:9000 */
  mediaOrigin?: string;
}

export function buildContentSecurityPolicy({ nonce, isDev, mediaOrigin }: CspOptions): string {
  const media = ["'self'", "blob:", "data:", mediaOrigin].filter(Boolean).join(" ");
  const directives: Record<string, string> = {
    "default-src": "'self'",
    "script-src": `'self' 'nonce-${nonce}' 'strict-dynamic'${isDev ? " 'unsafe-eval'" : ""}`,
    // Inline style attributes are needed for runtime brand colors (CSS custom properties).
    "style-src": "'self' 'unsafe-inline'",
    "img-src": media,
    "media-src": media,
    "font-src": "'self'",
    "connect-src": `'self'${isDev ? " ws:" : ""}`,
    "object-src": "'none'",
    "base-uri": "'self'",
    "form-action": "'self'",
    "frame-ancestors": "'none'",
  };
  if (!isDev) {
    directives["upgrade-insecure-requests"] = "";
  }
  return Object.entries(directives)
    .map(([key, value]) => (value ? `${key} ${value}` : key))
    .join("; ");
}
