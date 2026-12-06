# Estratégia de testes

## Pirâmide adotada

| Nível | Ferramentas | Escopo |
|---|---|---|
| Unitário (backend) | Pytest | Regras de domínio (preço, slug, cores, senha, matriz de permissões, bloqueio de login, telas, ativação, visibilidade, assinatura de arquivos), hash Argon2id, emissão/expiração/assinatura de JWT, regra de dependência entre camadas |
| Integração (backend) | Pytest + `TestClient` + **PostgreSQL 17 real** | Endpoints completos com banco migrado por Alembic: cadastro, login, logout/revogação, CSRF, Origin, bloqueio de tentativas, papéis, isolamento entre estabelecimentos, constraints do banco |
| Unitário/componente (frontend) | Vitest + React Testing Library + jsdom | Formatação monetária, contraste, CSP, validação de formulários, estados de carregamento e erro, cliente HTTP (CSRF, erros), componentes acessíveis |
| Fluxo (E2E) | Playwright (consolidação) | Fluxos administrativos e navegação pública |

Não há substituição do PostgreSQL por SQLite: constraints, FKs compostas, `ON CONFLICT` e índices funcionais são verificados no banco real.

## Banco de testes

- O Compose cria o banco `menu_test` (script `backend/scripts/init-test-db.sql`).
- `TEST_DATABASE_URL` (padrão `postgresql+psycopg://menu:menu@localhost:5433/menu_test`).
- A sessão de testes recria o schema `public` e executa `alembic upgrade head`; entre testes as tabelas são truncadas.
- Testes de integração recebem automaticamente o marcador `integration` (`pytest -m "not integration"` executa apenas os unitários).

## Comandos

```bash
# Backend
cd backend
.venv/bin/ruff check app tests migrations
.venv/bin/ruff format --check app tests migrations
.venv/bin/pytest tests/unit -q
.venv/bin/pytest -q --cov --cov-report=term --cov-report=html --cov-fail-under=80

# Migrations (ciclo completo + divergência)
DATABASE_URL=postgresql+psycopg://menu:menu@localhost:5433/menu_test .venv/bin/alembic upgrade head
DATABASE_URL=... .venv/bin/alembic downgrade base && DATABASE_URL=... .venv/bin/alembic upgrade head
DATABASE_URL=... .venv/bin/alembic check

# Frontend
cd frontend
pnpm lint && pnpm typecheck
pnpm test
pnpm test:coverage
pnpm build

# Auditoria de dependências
cd backend && .venv/bin/pip-audit --strict --disable-pip -r requirements.txt
cd frontend && pnpm audit --audit-level high
```

## Cobertura

- Meta inicial: **80%** para as regras de negócio críticas. O backend aplica `--cov-fail-under=80` na CI.
- Relatórios: `backend/htmlcov/`, `backend/reports/coverage.xml` (CI) e `frontend/coverage/` (HTML, LCOV e `coverage-summary.json`).
- No frontend, a cobertura global inclui páginas e componentes de layout ainda verificados apenas por build e testes de fluxo. A meta de 80% é acompanhada para `src/lib`, `src/services` e `src/features`.
- Nenhum teste é criado apenas para elevar o percentual.

## Verificações manuais por incremento

| Incremento | Verificação |
|---|---|
| 1 | Cadastro → painel → logout pelo proxy Next.js; redirecionamento sem sessão; cabeçalho CSP com nonce |

## Procedimento de desempenho (RNF03)

A ser executado na consolidação, com o seed de desempenho (20 produtos × 3 telas):

1. Build de produção (`pnpm build && pnpm start`) e backend sem `--reload`.
2. Aquecimento: 3 carregamentos descartados; cold start medido separadamente após reinício dos serviços.
3. Chrome DevTools (Lighthouse/Performance): viewport 390 × 844, cache desabilitado, rede personalizada 4 Mbps down / 1 Mbps up / 150 ms RTT, CPU 4× mais lenta.
4. 12 medições do LCP em `/m/{slug}` (tela de entrada) e no feed; registrar todas, a mediana e quantas ficaram ≤ 2,5 s (meta: ≥ 9 de 12).
5. Registrar os resultados em `docs/evidence/performance.md` sem arredondamentos favoráveis.

## Registro de execuções

Ver [evidence/test-runs.md](evidence/test-runs.md).
