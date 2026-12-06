# Estratégia de testes

## Pirâmide adotada

| Nível | Ferramentas | Escopo |
|---|---|---|
| Unitário (backend) | Pytest | Regras de domínio (preço, slug, cores, senha, matriz de permissões, bloqueio de login, telas, ativação, visibilidade, assinatura de arquivos), hash Argon2id, emissão/expiração/assinatura de JWT, regra de dependência entre camadas |
| Integração (backend) | Pytest + `TestClient` + **PostgreSQL 17 real** + **Object Storage S3 real (SeaweedFS)** | Endpoints completos com banco migrado por Alembic: cadastro, login, logout/revogação, CSRF, Origin, bloqueio de tentativas, papéis, isolamento entre estabelecimentos, constraints do banco, mídias e publicações; adaptador S3 (gravação, política de leitura pública, escrita anônima negada) |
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
- Relatórios: `backend/reports/` (HTML em `htmlcov/`, `coverage.json`, `coverage.xml`, JUnit) e `frontend/coverage/` (HTML, LCOV e `coverage-summary.json`) e `frontend/test-results/junit.xml`. Os diretórios são gerados localmente e não são versionados; na CI eles são publicados como artefatos.
- Exclusões de cobertura (revisadas em 06/12/2026):
  - backend: apenas linhas cujo corpo é `...` (métodos de `Protocol` em `application/ports.py`), `if TYPE_CHECKING:` e 12 ramos defensivos marcados com `# pragma: no cover` (registro não encontrado após verificação garantida por chave estrangeira);
  - frontend: apenas arquivos de declaração `*.d.ts`.
  - Antes da revisão, o padrão `\.\.\.` excluía também funções reais com `...` em anotações de tipo, e os layouts do Next.js e o pacote `app/cli` estavam fora do relatório. Isso foi corrigido nos commits `07cea40` e `cac912c`.
- No frontend, a cobertura global inclui páginas e componentes de layout ainda verificados apenas por build e testes de fluxo. A meta de 80% é acompanhada para `src/lib`, `src/services` e `src/features`.
- Nenhum teste é criado apenas para elevar o percentual.

## Resultados de 06/12/2026 (evidência da Experiência Prática III)

Execução local no commit `cac912c` (branch `feature/test-evidence`, a partir da `main` em `f6fcb7c`).

Ambiente: macOS 14.5 (Intel); Python 3.12.16; Node.js 22.13.0; pnpm 9.15.9; PostgreSQL 17.0 (cluster local na porta 5433, banco `menu_test`); SeaweedFS 4.56 (`weed server -s3`, porta 8333, com credenciais). Os testes S3 foram executados com `S3_TEST_REQUIRED=1`, que faz o teste falhar, em vez de ser ignorado, se o storage estiver indisponível.

### Execução dos testes

| Camada / suíte | Executados | Aprovados | Reprovados | Ignorados | Tempo (JUnit) |
|---|---:|---:|---:|---:|---:|
| Frontend — Vitest + RTL (unitários e de componente) | 93 | 93 | 0 | 0 | 4,86 s |
| Backend — unitários (`tests/unit`) | 135 | 135 | 0 | 0 | 0,99 s |
| Backend — integração (`tests/integration`, PostgreSQL + S3 reais) | 106 | 106 | 0 | 0 | 52,61 s |
| **Total** | **334** | **334** | **0** | **0** | **58,46 s** |

Distribuição dos 106 testes de integração: `test_auth` 29, `test_products` 16, `test_publications` 16, `test_media` 13, `test_restaurant_and_users` 13, `test_categories` 10, `test_tenant_isolation` 5, `test_storage_s3` 4 (SeaweedFS real).

Aviso não bloqueante nos testes de integração: `StarletteDeprecationWarning` sobre o uso do `httpx` pelo `TestClient` (biblioteca de terceiros).

### Cobertura de código

| Camada | Linhas testáveis | Linhas cobertas | Cobertura de linhas | Branches | Branches cobertos | Cobertura de branches |
|---|---:|---:|---:|---:|---:|---:|
| Backend (`app/`, unitários + integração) — coverage.py | 2.545 | 2.485 | 97,64% | 312 | 267 | 85,58% |
| Frontend (`src/`) — V8 | 925 | 498 | 53,84% | 996 | 485 | 48,69% |
| **Consolidado** | **3.470** | **2.983** | **85,97% ≈ 86%** | — | — | — |

- Fórmula consolidada: 2.983 ÷ 3.470 × 100 = 85,97%, arredondado para **86%**.
- O backend reporta também a cobertura combinada de linhas e branches calculada pelo coverage.py: 96,32%. A CI exige no mínimo 80% (`--cov-fail-under=80`).
- No frontend, a métrica de **linhas** do V8 é usada no consolidado. As demais métricas: statements 52,09% (546/1.048) e funções 41,80% (130/311).
- Linhas e branches têm unidades diferentes entre coverage.py e V8, por isso não há consolidado de branches.
- Cobertura baixa no frontend: componentes sem testes dedicados (`RestaurantSettingsForm`, `ProductsList`, `PublicationsManager`, `MediaLibrary`, `AdminShell`, `DashboardView`), `middleware.ts`, `lib/server-api.ts` e as páginas e layouts do App Router (0%). Esses itens serão exercitados pelos testes E2E da consolidação e por novos testes de componente; nenhuma exclusão foi feita para melhorar o percentual.

### Comandos para reproduzir

Pré-requisitos: PostgreSQL 17 com o banco `menu_test` acessível em `localhost:5433` (usuário e senha `menu`) e um Object Storage S3 compatível. Com Docker: `docker compose up -d db storage` (S3 na porta 9000). Sem Docker, como neste ambiente: cluster PostgreSQL local e `weed server -s3` (porta 8333).

```bash
# Backend — unitários + integração com cobertura (na raiz do repositório)
cd backend
export TEST_DATABASE_URL=postgresql+psycopg://menu:menu@localhost:5433/menu_test
export S3_TEST_ENDPOINT=http://localhost:8333          # http://localhost:9000 com o Docker Compose
export S3_TEST_ACCESS_KEY=menu-dev-access S3_TEST_SECRET_KEY=menu-dev-secret-key
export S3_TEST_REQUIRED=1
rm -rf reports .coverage && mkdir -p reports
.venv/bin/pytest tests/unit -v --cov --cov-report= --junitxml=reports/junit-unit.xml
.venv/bin/pytest tests/integration -v --cov --cov-append --cov-report=term \
  --cov-report=json:reports/coverage.json --cov-report=html:reports/htmlcov \
  --cov-fail-under=80 --junitxml=reports/junit-integration.xml
.venv/bin/coverage report --format=total        # total combinado (linhas + branches)
open reports/htmlcov/index.html                  # relatório HTML (macOS)

# Frontend — testes com cobertura
cd ../frontend
pnpm test:coverage
open coverage/index.html
```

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
