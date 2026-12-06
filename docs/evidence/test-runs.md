# Execuções de testes registradas

Resultados copiados de execuções reais. Cada linha corresponde a uma execução local ao final de um incremento ou a uma execução de CI.

| Data | Escopo | Ambiente | Comando | Resultado | Cobertura |
|---|---|---|---|---|---|
| 06/12/2026 | Backend — unitários + integração (incremento 1) | macOS 14.5 (Intel), Python 3.12.16, PostgreSQL 17 local (EDB, porta 5433) | `pytest -q --cov --cov-fail-under=80` | 170 aprovados, 0 falhas | 94,94% (linhas + ramos, `app/`) |
| 06/12/2026 | Backend — lint/format | idem | `ruff check` / `ruff format --check` (app, tests, migrations) | aprovado | — |
| 06/12/2026 | Backend — migrations | idem | `alembic upgrade head` → `downgrade base` → `upgrade head` → `check` | aprovado, sem divergências | — |
| 06/12/2026 | Backend — auditoria | idem | `pip-audit --strict -r requirements.txt` | sem vulnerabilidades conhecidas (após atualização do Pillow para 13.0.0) | — |
| 06/12/2026 | Frontend — Vitest (incremento 1) | Node 22.13.0, pnpm 9.15.9 | `pnpm test:coverage` | 53 aprovados, 0 falhas | 69,04% linhas (global); `src/features/auth` 89,71% linhas |
| 06/12/2026 | Frontend — lint, tipos, build | idem | `pnpm lint`, `pnpm typecheck`, `pnpm build` | aprovados | — |
| 06/12/2026 | Frontend — auditoria | idem | `pnpm audit --audit-level high` | sem vulnerabilidades conhecidas (com override `postcss ^8.5.23`) | — |
| 06/12/2026 | Verificação manual pelo proxy | backend `uvicorn` + `next dev` | `curl` em `/api/v1/auth/register`, `PATCH /restaurant`, `/admin` com e sem cookie | 201, 200, 200, 307 → `/login?expired=1` | — |
| 06/12/2026 | Backend — unitários + integração (incremento 2) | idem incremento 1 | `pytest -q --cov --cov-fail-under=80` | 198 aprovados, 0 falhas | 96% |
| 06/12/2026 | Frontend — Vitest (incremento 2) | Node 22.13.0 | `pnpm test:coverage` | 76 aprovados, 0 falhas | 60% linhas (global); `src/lib` 82,6%; `src/features/auth` 89,7%; `ProductForm.tsx` 89,1%; `ProductsList.tsx` e páginas sem teste de componente (cobertas por E2E na consolidação) |
| 06/12/2026 | Frontend — lint, tipos, build, auditoria (incremento 2) | idem | `pnpm lint`, `pnpm typecheck`, `pnpm build`, `pnpm audit --audit-level high` | aprovados; sem vulnerabilidades | — |
| 06/12/2026 | Verificação manual pelo proxy (incremento 2) | `uvicorn` + `next dev` | login, criação de categoria e produto via `/api/v1`, GET de `/admin`, `/admin/categories`, `/admin/products`, `/admin/products/new`, `/admin/settings` | 200, 201, 201 e 200 em todas as páginas | — |
| 06/12/2026 | Backend — unitários + integração (incremento 3) | idem; S3 compatível local (servidor `moto`) em `localhost:9000` para `test_storage_s3.py` | `S3_TEST_ENDPOINT=… pytest -q --cov --cov-fail-under=80` | 239 aprovados, 0 falhas, 0 ignorados | 96% |
| 06/12/2026 | Backend — Ruff, `alembic check`, `pip-audit` (incremento 3) | idem | ver README | aprovados; sem divergência de schema; sem vulnerabilidades | — |
| 06/12/2026 | Frontend — Vitest (incremento 3) | Node 22.13.0 | `pnpm test:coverage` | 93 aprovados, 0 falhas | 54,6% linhas (global) |
| 06/12/2026 | Frontend — lint, tipos, build, auditoria (incremento 3) | idem | `pnpm lint`, `pnpm typecheck`, `pnpm build`, `pnpm audit --audit-level high` | aprovados; sem vulnerabilidades | — |
| 06/12/2026 | Verificação manual pelo proxy (incremento 3) | `uvicorn` + `next dev` + S3 local | upload de JPEG 2000×1500 → WebP 1600×1200; GET da URL pública da mídia; criação de publicação, tela de imagem e ativação; GET de `/admin/publications`, `/admin/publications/{id}`, `/admin/media`, `/admin/settings` | 201; 200 `image/webp`; 201, 201, 200; 200 em todas as páginas; CSP com `img-src … http://localhost:9000` | — |

Observação: o Docker Compose não foi executado localmente. O Colima depende do QEMU, cuja compilação a partir do código-fonte pelo Homebrew falhou neste ambiente (macOS 14 em Intel, suporte Tier 3, erro de compilação em `hw/arm/fsl-imx8mm.c`). Por isso o PostgreSQL 17 dos testes é um cluster temporário criado com os binários locais. O Object Storage foi substituído localmente por um servidor S3 compatível (`moto`), e no CI os testes do adaptador usam MinIO. O `docker-compose.yml` foi validado apenas com `docker compose config`.
