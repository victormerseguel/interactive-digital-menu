# ADR-0004 — API acessada na mesma origem via rewrite do Next.js

- Situação: Aceita
- Data: 06/12/2026

## Contexto

Cookies de sessão entre origens diferentes exigem `SameSite=None`, CORS com credenciais e cuidados adicionais contra CSRF.

## Decisão

- O navegador acessa somente a origem do frontend. O `next.config.ts` reescreve `/api/:path*` para `BACKEND_URL/api/:path*`.
- Componentes de servidor (SSR) chamam o backend diretamente por `BACKEND_URL` (rede interna).
- O CORS do backend fica restrito a `CORS_ORIGINS`, útil apenas para ferramentas ou clientes alternativos.

## Consequências

- Cookies `SameSite=Lax` funcionam sem configuração extra.
- Em produção, um proxy reverso pode servir as duas aplicações sob o mesmo domínio, sem alterações de código.
- O limite de tamanho de corpo do rewrite deve acomodar uploads de vídeo. A configuração está em `next.config.ts` e documentada no README.
