# Registros de decisões arquiteturais (ADR)

Formato simples: contexto, decisão, consequências. Situação: *Aceita*, *Substituída* ou *Proposta*.

| ADR | Título | Situação |
|---|---|---|
| [0001](0001-layered-modular-monolith.md) | Monorepo com monólito modular em camadas | Aceita |
| [0002](0002-session-authentication.md) | Sessão por JWT em cookie HttpOnly com CSRF vinculado | Aceita |
| [0003](0003-multi-tenant-integrity.md) | Isolamento multi-tenant com chaves estrangeiras compostas | Aceita |
| [0004](0004-same-origin-api-proxy.md) | API acessada na mesma origem via rewrite do Next.js | Aceita |
| [0005](0005-media-storage.md) | Armazenamento e validação de mídias em Object Storage S3 | Aceita |
| [0006](0006-local-development-environment.md) | Ambiente local com Docker Compose | Aceita |
| [0007](0007-generated-demo-media.md) | Mídias de demonstração geradas localmente | Aceita |
| [0008](0008-seaweedfs-development-storage.md) | SeaweedFS como Object Storage S3 de desenvolvimento (substitui o MinIO) | Aceita |
