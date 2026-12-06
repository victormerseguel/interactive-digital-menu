# Execuções do GitHub Actions

Execuções reais do workflow [`ci.yml`](../../../.github/workflows/ci.yml), consultadas na API pública do GitHub. Cada execução tem três jobs: **Frontend** (lint, tipos, testes, build), **Backend** (lint, migrations, testes unitários e de integração) e **Dependency audit**.

| Data (UTC) | Execução | Evento | Branch | Commit | Resultado |
|---|---|---|---|---|---|
| 06/12/2026 19:00 | [47688763193](https://github.com/victormerseguel/interactive-digital-menu/actions/runs/47688763193) | push | `feature/project-foundation` | `308ef8f` | ✅ 3/3 jobs |
| 06/12/2026 19:00 | [47688766255](https://github.com/victormerseguel/interactive-digital-menu/actions/runs/47688766255) | push | `feature/product-management` (branch ainda apontando para `308ef8f`) | `308ef8f` | ✅ 3/3 jobs |
| 06/12/2026 19:44 | [47693319501](https://github.com/victormerseguel/interactive-digital-menu/actions/runs/47693319501) | pull_request (#1) | `feature/project-foundation` | `308ef8f` | ✅ 3/3 jobs |
| 06/12/2026 19:45 | [47693345368](https://github.com/victormerseguel/interactive-digital-menu/actions/runs/47693345368) | push (merge do PR #1) | `main` | `81a5763` | ✅ 3/3 jobs |
| 06/12/2026 19:46 | [47693535471](https://github.com/victormerseguel/interactive-digital-menu/actions/runs/47693535471) | push | `feature/publication-management` | `4fad961` | ❌ Backend: etapa "Start S3-compatible storage (MinIO)" saiu com código 125 (imagem `minio/minio` indisponível); testes de integração não executados. Frontend e auditoria ✅ |
| 06/12/2026 19:47 | [47693550811](https://github.com/victormerseguel/interactive-digital-menu/actions/runs/47693550811) | push | `feature/product-management` | `d2ee541` | ✅ 3/3 jobs |
| 06/12/2026 19:48 | [47693722511](https://github.com/victormerseguel/interactive-digital-menu/actions/runs/47693722511) | pull_request (#2) | `feature/product-management` | `d2ee541` | ✅ 3/3 jobs |
| 06/12/2026 19:49 | [47693744127](https://github.com/victormerseguel/interactive-digital-menu/actions/runs/47693744127) | pull_request (#3) | `feature/publication-management` | `4fad961` | ❌ mesma causa da execução 47693535471 |
| 06/12/2026 19:50 | [47693926990](https://github.com/victormerseguel/interactive-digital-menu/actions/runs/47693926990) | push (merge do PR #2) | `main` | `b074903` | ✅ 3/3 jobs |

Correção da falha: commits `4ee667d` (Compose) e `28a0b8c` (CI), conforme o [ADR-0008](../../decisions/0008-seaweedfs-development-storage.md). O resultado da nova execução será registrado aqui depois do push.

Aviso recorrente (não bloqueante): `actions/checkout@v4`, `actions/setup-python@v5` e `actions/upload-artifact@v4` usam Node.js 20, descontinuado nos runners, e estão sendo executados com Node.js 24.
