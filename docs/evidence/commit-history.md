# Histórico de commits

Extraído do histórico real do Git (`git log` da `main` remota e da branch atual, incluindo os merge commits dos Pull Requests), sem edição das mensagens ou datas. Atualizado ao final de cada incremento. Commits que atualizam este próprio arquivo aparecem na atualização seguinte.

Comando de extração:

```bash
git log --reverse --topo-order --date=format:%d/%m/%Y --pretty=format:'%h|%s|%ad' origin/main HEAD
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
| `5523df2` | docs: record increment 1 status, testing strategy and evidence | 06/12/2026 | — | README completo, estratégia de testes, matriz de rastreabilidade, execuções de testes, histórico de commits e registro de problemas do incremento 1. |
| `308ef8f` | docs: add increment 1 pull request description | 06/12/2026 | — | Descrição do Pull Request do incremento 1 (contexto, testes, checklists, autorrevisão). |
| `81a5763` | Merge pull request #1 from victormerseguel/feature/project-foundation | 06/12/2026 | — | Integração do PR #1 (incremento 1) na main com merge commit, sem squash. |
| `0b845e8` | feat: implement category and product management API | 06/12/2026 | RF03, RF04, RF05, RF06 | API de categorias (CRUD, ordenação, exclusão protegida) e produtos (CRUD, filtros, paginação, disponibilidade), contagens do painel e testes de papéis e isolamento. |
| `676e9aa` | feat: add admin dashboard, category, product and settings pages | 06/12/2026 | RF03–RF06, RNF04 | Páginas administrativas: painel com indicadores, categorias com reordenação acessível, produtos com formulário validado e switch de disponibilidade, configurações com pré-visualização da identidade. |
| `b1ec73b` | test: cover product form submission and API error mapping | 06/12/2026 | RF04, RNF04 | Testes do formulário de produto: preço decimal normalizado, foco no primeiro erro e mapeamento de erros da API. |
| `d2ee541` | docs: record increment 2 status, evidence and pull request description | 06/12/2026 | — | Status do incremento 2 no roadmap, matriz de rastreabilidade, execuções de testes, histórico de commits e descrição do PR. |
| `b074903` | Merge pull request #2 from victormerseguel/feature/product-management | 06/12/2026 | — | Integração do PR #2 (incremento 2) na main com merge commit, sem squash. |
| `6c08aee` | feat: implement media upload and publication management API | 06/12/2026 | RF07, RNF02 | API de mídias (upload validado por assinatura, WebP sem metadados, S3, exclusão protegida) e de publicações/telas (ativação condicionada a mídia, ordenação, limites), limite de corpo, 413/503 e testes. |
| `5fda389` | ci: run S3 storage adapter tests against MinIO | 06/12/2026 | RNF02 | CI: MinIO em container para os testes do adaptador S3. |
| `09837c8` | fix: use explicit accessible names for per-item admin actions | 06/12/2026 | RNF04 | Correção: nomes acessíveis explícitos nas ações por item (espaço perdido no sufixo oculto). |
| `273eaa3` | feat: add media library, publication list and slide editor with preview | 06/12/2026 | RF07, RNF04 | Biblioteca de mídias, lista de publicações, editor de telas com pré-visualização, logotipo nas configurações e .env.example do frontend. |
| `4fad961` | docs: record increment 3 status, evidence and pull request description | 06/12/2026 | — | Status do incremento 3: roadmap, rastreabilidade, execuções de testes, registro de problemas, ADR-0005, arquitetura, README e descrição do PR. |
| `4ee667d` | fix: replace discontinued MinIO image with SeaweedFS in Docker Compose | 06/12/2026 | RNF03 | Correção: imagem minio/minio descontinuada substituída por SeaweedFS 4.56 no Docker Compose; ADR-0008. |
| `28a0b8c` | ci: run S3 adapter tests against SeaweedFS and fail if storage is missing | 06/12/2026 | RNF02, RNF03 | CI: testes do adaptador S3 contra SeaweedFS, falha explícita sem storage e verificação real de leitura pública. |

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

### `5523df2` — 06/12/2026

```text
docs: record increment 1 status, testing strategy and evidence

Expand the README with setup, environment, migration, test, CI and
security instructions. Add the testing strategy, the traceability
matrix, real test run results, the commit history extracted from git
and the issues found during the increment.
```

### `308ef8f` — 06/12/2026

```text
docs: add increment 1 pull request description
```

### `81a5763` — 06/12/2026

```text
Merge pull request #1 from victormerseguel/feature/project-foundation

Feature/project foundation
```

### `0b845e8` — 06/12/2026

```text
feat: implement category and product management API

RF03: create, list, edit, activate/deactivate, reorder (full list) and
delete categories with case-insensitive unique names per restaurant;
deletion is blocked while products exist.
RF04/RF05: create and partially update products with decimal prices
serialized as strings, manager-declared allergens and categories
checked against the session restaurant.
RF06: dedicated availability endpoint allowed for editors.

Adds paginated product listing with escaped search, dashboard counts
and integration tests for roles and cross-tenant access.
```

### `676e9aa` — 06/12/2026

```text
feat: add admin dashboard, category, product and settings pages

RF03: category management with inline editing, activation, deletion
confirmation and accessible up/down reordering announced to screen
readers. RF04/RF05: product list with search, category filter and
pagination plus a validated product form (decimal price input,
mandatory manager-declared allergens). RF06: availability switch with
textual state. Restaurant settings with brand color preview and
contrast feedback, owner-only slug and status options, and dashboard
counts. Controls follow the session permissions.
```

### `b1ec73b` — 06/12/2026

```text
test: cover product form submission and API error mapping
```

### `d2ee541` — 06/12/2026

```text
docs: record increment 2 status, evidence and pull request description
```

### `b074903` — 06/12/2026

```text
Merge pull request #2 from victormerseguel/feature/product-management

Feature/product management
```

### `6c08aee` — 06/12/2026

```text
feat: implement media upload and publication management API

RF07: media library with uploads validated by binary signature and
size (SVG/HTML rejected), images re-encoded to WebP without metadata
and stored in S3-compatible object storage; deletion blocked while the
media is used by a slide or as the restaurant logo. Publications are
created inactive with a product information slide, accept image,
video, text and product_info slides (alt text required for media,
poster only for videos, at most 10 slides), can be reordered and are
activated only with at least one audiovisual slide. Request bodies are
size-limited before parsing and storage failures return 503.
```

### `5fda389` — 06/12/2026

```text
ci: run S3 storage adapter tests against MinIO
```

### `09837c8` — 06/12/2026

```text
fix: use explicit accessible names for per-item admin actions

Visually hidden suffixes such as 'Editar<span> Nome</span>' were
computed as 'EditarNome' because the leading space was dropped.
aria-label now provides the full name, starting with the visible text.
```

### `273eaa3` — 06/12/2026

```text
feat: add media library, publication list and slide editor with preview

RF07: media library with client-side type and size pre-checks, upload
and safe deletion; publication list in menu order with accessible
reordering and visibility status explained in text; slide editor with
image, video (optional poster), text and product information slides,
required alt text, reordering, editing, deletion and activation rules
mirrored from the API; phone-sized preview with scroll snap and
buttons. Restaurant logo selection in settings. Native development
now has a frontend .env.example so the CSP allows the media origin.
```

### `4fad961` — 06/12/2026

```text
docs: record increment 3 status, evidence and pull request description
```

### `4ee667d` — 06/12/2026

```text
fix: replace discontinued MinIO image with SeaweedFS in Docker Compose

The minio/minio repository is no longer available on Docker Hub, so
the storage service could not start. SeaweedFS 4.56 (pinned) provides
the S3 API with credentials from the existing S3_ACCESS_KEY_ID and
S3_SECRET_ACCESS_KEY variables and honors the bucket policy that keeps
only the restaurants/ prefix publicly readable. The S3 port is
published on host port 9000, so endpoint, public media URL and CSP
settings are unchanged. Recorded in ADR-0008.
```

### `28a0b8c` — 06/12/2026

```text
ci: run S3 adapter tests against SeaweedFS and fail if storage is missing

The MinIO image used by the storage step no longer exists, which made
the backend job fail with exit code 125 before the integration tests.
CI now starts SeaweedFS 4.56, waits for its health endpoint and prints
the container logs on timeout. With S3_TEST_REQUIRED=1 an unreachable
endpoint fails the S3 tests instead of skipping them. The public-read
test now checks real anonymous access (prefix readable, other keys and
listing denied, anonymous writes rejected) rather than the policy JSON
shape, which differs between providers.
```
