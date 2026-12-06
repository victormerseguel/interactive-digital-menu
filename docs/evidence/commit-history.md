# Histórico de commits

Extraído do histórico real do Git (`git log`), sem edição das mensagens ou datas. Atualizado ao final de cada incremento. Commits de atualização deste próprio arquivo aparecem na atualização seguinte.

Comando de extração:

```bash
git log --reverse --date=format:%d/%m/%Y --pretty=format:'%h|%s|%ad'
```

## Resumo

| SHA | Mensagem (assunto) | Data | Requisitos | Alterações |
|---|---|---|---|---|
| `99798fc` | Initial commit | 06/12/2026 | — | Criação do repositório no GitHub (commit inicial do autor). |
| `6f84089` | Update README.md | 06/12/2026 | — | Descrição inicial do projeto no README (commit do autor). |
| `3184383` | docs: add requirements, architecture, ADRs and validation plan | 06/12/2026 | RF01–RF10, RNF01–RNF04 | Requisitos, matriz de permissões aprovada, arquitetura com diagramas, 7 ADRs, roadmap, roteiro de validação e template de PR. |
| `d6f00af` | chore: initialize Next.js frontend with tests and security headers | 06/12/2026 | RNF02, RNF04 | Frontend Next.js 15/React 19/TS strict/Tailwind 4, Vitest, formatação monetária, contraste WCAG, CSP com nonce. |
| `b4e2d27` | feat: add domain model, database schema and initial migration | 06/12/2026 | RF01–RF07, RNF02 | Entidades e regras de domínio, modelos ORM com FKs compostas multi-tenant, migration inicial, lockfiles com hashes e testes unitários. |
| `3b4fd20` | feat: implement restaurant registration, authentication and tenant isolation | 06/12/2026 | RF01, RF02, RNF01, RNF02 | Cadastro transacional, login Argon2id/JWT em cookie HttpOnly, CSRF, logout com revogação, bloqueio de tentativas, papéis, isolamento e testes de integração. |
| `c248d00` | chore: add Docker Compose environment and container images | 06/12/2026 | RNF03 | Docker Compose com PostgreSQL 17, MinIO, backend e frontend; imagens não-root; .env.example. |
| `320f1b0` | fix: cap failed logins per account regardless of origin | 06/12/2026 | RNF01 | Correção: limite de falhas por conta independente da origem após constatar que X-Forwarded-For podia ser falsificado via proxy. |
| `d2c6486` | feat: add administrative login, registration and session shell | 06/12/2026 | RF01, RF02, RNF04 | Telas de login e cadastro com validação e mensagens acessíveis, layout administrativo com verificação de sessão no servidor e logout. |
| `3b13414` | build: upgrade Pillow to 13 to fix reported vulnerabilities | 06/12/2026 | RNF02 | Atualização do Pillow para 13.0.0 por vulnerabilidades reportadas pelo pip-audit. |
| `e02f403` | ci: configure lint, test, build, migration and dependency audit workflow | 06/12/2026 | — | Pipeline de CI: frontend, backend (PostgreSQL 17, migrations, cobertura ≥ 80%) e auditoria de dependências. |

## Mensagens completas

### `99798fc` — 06/12/2026

```text
Initial commit
```

### `6f84089` — 06/12/2026

```text
Update README.md
```

### `3184383` — 06/12/2026

```text
docs: add requirements, architecture, ADRs and validation plan

Document RF01-RF10 and RNF01-RNF04 with the approved role permission
matrix, the layered architecture with data model and multi-tenant
strategy, seven architecture decision records, the incremental roadmap,
the external validation script and the pull request template.
```

### `d6f00af` — 06/12/2026

```text
chore: initialize Next.js frontend with tests and security headers

Set up Next.js 15 (App Router), React 19.2, TypeScript strict and
Tailwind CSS 4 with platform design tokens and runtime brand variables.
Add Vitest with React Testing Library, price formatting and WCAG
contrast helpers, a nonce-based Content Security Policy middleware and
the same-origin rewrite of /api to the backend.
```

### `b4e2d27` — 06/12/2026

```text
feat: add domain model, database schema and initial migration

Model restaurants, users, categories, products, media assets,
publications and slides as framework-independent domain entities with
their business rules (slug, colors, currency, password policy, role
permission matrix, login lockout, decimal prices, slide validation,
publication activation and public visibility).

Map them to PostgreSQL with SQLAlchemy 2 using UUID keys, UTC
timestamps, NUMERIC(10,2) prices, check constraints and composite
foreign keys that include restaurant_id to prevent cross-tenant
references. Add the initial Alembic migration and pinned, hashed
dependency lockfiles.
```

### `3b4fd20` — 06/12/2026

```text
feat: implement restaurant registration, authentication and tenant isolation

RF01: transactional registration of a restaurant and its owner with
duplicate slug/email detection.
RF02/RNF01: email and password login with Argon2id (pwdlib), 30-minute
JWT session (PyJWT) in an HttpOnly SameSite cookie, CSRF token bound to
the session claim, Origin verification, logout revocation by jti and a
15-minute lockout after five failures per account and origin plus a
per-origin limit.

Authorization follows the approved role matrix and every administrative
use case takes the restaurant from the authenticated session. Includes
restaurant settings and owner-only user management endpoints,
centralized error handling, security headers and integration tests on
PostgreSQL covering cross-tenant access.
```

### `c248d00` — 06/12/2026

```text
chore: add Docker Compose environment and container images

Define PostgreSQL 17 (host port 5433), MinIO, backend and frontend
services with health checks, a dedicated integration test database,
non-root multi-stage images for both applications, migrations on
backend start-up and a documented .env.example without real secrets.
```

### `320f1b0` — 06/12/2026

```text
fix: cap failed logins per account regardless of origin

The Next.js proxy keeps a client-supplied X-Forwarded-For header, so
the per-origin lockout could be bypassed by rotating that header when
Next.js is the edge server. Add an origin-independent limit of 20
failures per account in 15 minutes and document that the production
edge proxy must overwrite X-Forwarded-For.
```

### `d2c6486` — 06/12/2026

```text
feat: add administrative login, registration and session shell

Add the login and restaurant registration pages with client-side
validation, Portuguese error messages mapped from API field errors,
duplicate-submission prevention and accessible error announcements.
The admin layout verifies the session on the server through the
backend, redirects to the login page when it is missing or expired and
renders a responsive shell with sidebar, header, skip link and logout.
The API client sends the CSRF header on unsafe requests.
```

### `3b13414` — 06/12/2026

```text
build: upgrade Pillow to 13 to fix reported vulnerabilities

pip-audit reported GHSA-78g4-xqwv-q3g8, CVE-2026-128066 and
CVE-2026-128067 for Pillow 12.3.0, fixed in 13.0.0. Lockfiles were
recompiled with hashes. Tests run with pytest pythonpath instead of an
editable install.
```

### `e02f403` — 06/12/2026

```text
ci: configure lint, test, build, migration and dependency audit workflow

Run independent frontend, backend and security jobs on pull requests to
main and on pushes to main, feature and fix branches with read-only
permissions. The backend job uses a PostgreSQL 17 service, checks
migrations (upgrade, downgrade, drift), runs unit and integration tests
with an 80% coverage gate and uploads JUnit and coverage reports.
The security job runs pnpm audit and pip-audit.
```
