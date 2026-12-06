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

Observação: o Docker Compose ainda não foi executado localmente nesta data. O runtime de containers (Colima com QEMU) estava em compilação a partir do código-fonte, e por isso o PostgreSQL 17 dos testes foi um cluster temporário criado com os binários locais. O arquivo foi validado com `docker compose config`.
