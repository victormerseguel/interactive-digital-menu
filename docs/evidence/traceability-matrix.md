# Matriz de rastreabilidade

Relaciona cada requisito à implementação, aos testes automatizados e às evidências. Atualizada ao final de cada incremento.

| Requisito | Implementação | Testes automatizados | Evidências | Situação |
|---|---|---|---|---|
| RF01 — Cadastro de estabelecimento | `backend/app/application/auth.py::register_restaurant`, `POST /api/v1/auth/register`, `frontend/src/features/auth/RegisterForm.tsx` | `tests/integration/test_auth.py::TestRegistration`, `tests/unit/test_restaurant_rules.py`, `frontend/tests/features/RegisterForm.test.tsx`, `auth-validation.test.ts` | `3b4fd20`, `d2c6486`; test-runs 06/12/2026 | ✅ |
| RF02 — Autenticação administrativa | `application/auth.py` (`login`, `authenticate`, `logout`), `presentation/dependencies.py`, `cookies.py`, `api/v1/auth.py`, `frontend/src/app/admin/layout.tsx`, `LoginForm.tsx` | `test_auth.py::TestLogin`, `TestLogoutAndCsrf`, `test_restaurant_and_users.py::TestRoleMatrix`, `LoginForm.test.tsx`, `api.test.ts` | `3b4fd20`, `d2c6486` | ✅ |
| RF03 — Categorias | — | — | — | ⏳ |
| RF04 — Cadastro de produtos | Domínio: `domain/products.py` | `tests/unit/test_product_rules.py` | `b4e2d27` | 🚧 (regras de domínio) |
| RF05 — Edição de produtos | Domínio: `Product.apply_details` | `test_product_rules.py` | `b4e2d27` | 🚧 |
| RF06 — Disponibilidade | Domínio: `Product.set_availability` | `test_product_rules.py` | `b4e2d27` | 🚧 |
| RF07 — Publicações audiovisuais | Domínio: `domain/publications.py`, `domain/media.py` | `test_publication_rules.py`, `test_media_rules.py` | `b4e2d27` | 🚧 (regras de domínio) |
| RF08 — QR Code | — | — | — | ⏳ |
| RF09 — Navegação bidimensional | — | — | — | ⏳ |
| RF10 — Filtragem por categorias | — | — | — | ⏳ |
| RNF01 — Credenciais e sessão | `infrastructure/security.py` (Argon2id, JWT), `domain/auth.py` (senha, bloqueio), `repositories/security.py` | `tests/unit/test_security.py`, `test_auth_rules.py::TestLockout`, `test_auth.py::TestLockout`, `TestLogoutAndCsrf` | `3b4fd20`, `320f1b0`, ADR-0002 | ✅ (HTTPS depende da implantação) |
| RNF02 — Segurança da aplicação | Matriz de papéis, FKs compostas, `middleware.py`, `errors.py`, CSP (`frontend/src/middleware.ts`), validação Pydantic | `test_tenant_isolation.py`, `test_restaurant_and_users.py`, `test_architecture.py`, `csp.test.ts` | `3b4fd20`, `d6f00af`, `3b13414`, ADR-0003 | 🚧 (uploads no incremento 3) |
| RNF03 — Desempenho e portabilidade | `docker-compose.yml`, Dockerfiles, `.env.example` | — | `c248d00`; Compose validado com `docker compose config` | 🚧 (execução do Compose e medições de LCP pendentes) |
| RNF04 — Acessibilidade | Componentes `Field`, `Alert`, `Button`, foco visível, `prefers-reduced-motion`, link "Pular para o conteúdo", contraste automático (`lib/color.ts`) | `color.test.ts`, `Alert.test.tsx`, `LoginForm.test.tsx` | `d6f00af`, `d2c6486` | 🚧 (feed público pendente) |
