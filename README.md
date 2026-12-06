# Cardápio Digital Interativo

Plataforma web multiestabelecimento de cardápios digitais audiovisuais e interativos para restaurantes, cafés e pequenos estabelecimentos gastronômicos.

Projeto desenvolvido no âmbito da disciplina de Projeto de Software do curso de Análise e Desenvolvimento de Sistemas da Cruzeiro do Sul Virtual.

## Problema

Muitos cardápios digitais apenas reproduzem o cardápio impresso em PDF ou em páginas estáticas e não aproveitam os recursos de interação dos dispositivos móveis. Fotografias e vídeos, que ajudam o cliente a decidir, ficam em segundo plano ou nem aparecem.

## Proposta e objetivos

Oferecer uma experiência de consulta inspirada em Reels e Stories: o consumidor navega **verticalmente entre produtos** e **horizontalmente entre os conteúdos** (fotos, vídeos, textos e informações) de cada produto, sem cadastro nem instalação de aplicativo. A inspiração nas redes sociais se restringe à navegação: não há curtidas, comentários nem seguidores.

O MVP permite que:

1. um estabelecimento se cadastre e seus gestores acessem uma área administrativa autenticada;
2. categorias, produtos e publicações audiovisuais sejam cadastrados e ordenados;
3. o consumidor acesse o cardápio por QR Code e consulte preços, ingredientes, alergênicos e disponibilidade;
4. os dados de cada estabelecimento permaneçam isolados.

O estabelecimento de referência da demonstração é o **Mangaba Brunch & Burger** (Portugal). **Todos os dados de demonstração são fictícios** e não representam cardápio, preços, ingredientes ou informações oficiais do estabelecimento.

## Funcionalidades

| Requisito | Funcionalidade | Situação |
|---|---|---|
| RF01 | Cadastro de estabelecimento e proprietário | ✅ |
| RF02 | Autenticação administrativa (sessão segura, logout, bloqueio de tentativas) | ✅ |
| RF03 | Categorias | ✅ |
| RF04 / RF05 | Cadastro e edição de produtos | ✅ (reflexo no cardápio público no incremento 4) |
| RF06 | Controle de disponibilidade | ✅ (alerta público no incremento 4) |
| RF07 | Publicações audiovisuais (fotos, vídeos, textos, informações) | ✅ |
| RF08 | URL pública e QR Code | ⏳ |
| RF09 | Navegação bidimensional | ⏳ |
| RF10 | Filtragem por categorias (desejável) | ⏳ |

Situação detalhada em [docs/roadmap.md](docs/roadmap.md). Requisitos completos em [docs/requirements.md](docs/requirements.md).

## Arquitetura

- Cliente-servidor com API REST (`/api/v1`, JSON).
- **Backend**: monólito modular em camadas (Presentation, Application, Domain, Infrastructure) inspirado na Clean Architecture.
- **Frontend**: Next.js (App Router); a API é acessada na mesma origem por meio de um rewrite `/api/*`.
- **Multi-tenant**: banco compartilhado com `restaurant_id` vindo sempre da sessão e chaves estrangeiras compostas que impedem relacionamentos entre estabelecimentos.

Detalhes, diagramas (Mermaid) e modelo de dados em [docs/architecture.md](docs/architecture.md). Decisões em [docs/decisions/](docs/decisions/).

## Stack tecnológica

| Camada | Tecnologias (versões em uso) |
|---|---|
| Frontend | Node.js 22, Next.js 15.5, React 19.2, TypeScript 5.9 (strict), Tailwind CSS 4, pnpm 9, Vitest, React Testing Library |
| Backend | Python 3.12, FastAPI, Pydantic 2, SQLAlchemy 2, Alembic, PyJWT 2, pwdlib (Argon2id), Boto3, Pillow, Pytest, Ruff |
| Dados | PostgreSQL 17, Object Storage compatível com S3 (SeaweedFS em desenvolvimento) |
| Infraestrutura | Docker, Docker Compose, GitHub Actions |

As versões exatas estão fixadas em `frontend/pnpm-lock.yaml`, `backend/requirements.txt` e `backend/requirements-dev.txt` (com hashes).

## Estrutura do repositório

```
├── .github/              # CI (workflows/ci.yml) e template de Pull Request
├── backend/
│   ├── app/
│   │   ├── domain/          # entidades e regras de negócio (somente biblioteca padrão)
│   │   ├── application/     # casos de uso, autorização, interfaces (ports)
│   │   ├── infrastructure/  # SQLAlchemy, repositórios, JWT, Argon2, S3, configuração
│   │   └── presentation/    # rotas FastAPI, schemas, dependências, erros
│   ├── migrations/       # Alembic
│   └── tests/            # unit/ e integration/ (PostgreSQL real)
├── frontend/
│   ├── src/              # app/, components/, features/, hooks/, services/, lib/, types/
│   └── tests/
├── docs/                 # requisitos, arquitetura, roadmap, testes, validação, ADRs, evidências
├── docker-compose.yml
└── .env.example
```

## Pré-requisitos

- Docker com Docker Compose v2 (Docker Desktop, ou Colima no macOS, ou Docker Engine no Linux).
- Para executar as aplicações fora de containers: Node.js 22 com pnpm 9 e Python 3.12.

## Variáveis de ambiente

Copie `.env.example` para `.env` (Compose) e para `backend/.env` (backend nativo). Todas as variáveis estão comentadas no arquivo. As principais são:

| Variável | Descrição |
|---|---|
| `APP_ENV` | `development`, `test` ou `production` (produção exige `JWT_SECRET` forte, cookies `Secure` e oculta `/api/docs`) |
| `DATABASE_URL` | Conexão PostgreSQL (`postgresql+psycopg://…`) |
| `JWT_SECRET` | Segredo de assinatura das sessões (≥ 32 caracteres aleatórios em produção) |
| `ALLOWED_ORIGINS` | Origem(ns) do frontend autorizadas a enviar requisições de alteração |
| `TRUSTED_PROXY_COUNT` | Quantidade de proxies confiáveis para `X-Forwarded-For` |
| `S3_*`, `MEDIA_PUBLIC_BASE_URL` | Object Storage e URL pública das mídias |
| `BACKEND_URL` | URL do backend usada pelo Next.js (rewrite e SSR) |

Nunca versione arquivos `.env` com segredos reais.

## Execução com Docker Compose

```bash
cp .env.example .env
docker compose up --build
```

- Aplicação: http://localhost:3000
- API e documentação OpenAPI: http://localhost:8000/api/docs
- Object Storage S3 (SeaweedFS): http://localhost:9000. As mídias são públicas somente no prefixo `restaurants/`; a listagem do bucket não é pública

O backend aplica as migrations automaticamente ao iniciar. O PostgreSQL fica exposto na porta **5433** do host, para não conflitar com instalações locais.

## Execução local (sem containers para as aplicações)

```bash
# Infraestrutura
docker compose up -d db storage

# Backend
cd backend
python3.12 -m venv .venv
.venv/bin/pip install --require-hashes -r requirements-dev.txt
cp ../.env.example .env            # ajuste se necessário
.venv/bin/alembic upgrade head
.venv/bin/uvicorn app.main:app --reload --port 8000

# Frontend (outro terminal)
cd frontend
cp .env.example .env.local         # BACKEND_URL e origem das mídias (CSP)
pnpm install
pnpm dev                           # http://localhost:3000
```

No Windows, use `.venv\Scripts\` no lugar de `.venv/bin/`.

## Migrations

```bash
cd backend
.venv/bin/alembic upgrade head                          # aplicar
.venv/bin/alembic downgrade -1                          # reverter a última
.venv/bin/alembic revision --autogenerate -m "descricao" # nova migration (revisar antes de versionar)
.venv/bin/alembic check                                 # verificar divergência entre modelos e banco
```

## Seed de demonstração

Disponível a partir do incremento 4 (ver roadmap).

## Testes e cobertura

```bash
# Backend (requer o PostgreSQL do Compose; usa o banco isolado menu_test)
cd backend
.venv/bin/ruff check app tests migrations && .venv/bin/ruff format --check app tests migrations
.venv/bin/pytest tests/unit                    # unitários
.venv/bin/pytest --cov --cov-report=html       # todos, com cobertura (htmlcov/)

# Frontend
cd frontend
pnpm lint && pnpm typecheck
pnpm test                                      # Vitest + React Testing Library
pnpm test:coverage                             # cobertura (coverage/)
pnpm build
```

Estratégia, comandos e resultados registrados em [docs/testing.md](docs/testing.md) e [docs/evidence/test-runs.md](docs/evidence/test-runs.md).

## Integração contínua

O workflow [`.github/workflows/ci.yml`](.github/workflows/ci.yml) executa em Pull Requests para `main` e em pushes para `main`, `feature/**` e `fix/**`:

- **frontend**: instalação com lockfile, lint, type checking, testes com cobertura e build de produção;
- **backend**: lint e formatação (Ruff), migrations (upgrade, downgrade e verificação de divergência) em PostgreSQL 17, testes unitários e de integração com meta mínima de 80% de cobertura;
- **security**: `pnpm audit` e `pip-audit`.

Relatórios JUnit e de cobertura são publicados como artefatos de cada execução.

## Segurança

- Senhas com no mínimo 12 caracteres, armazenadas com Argon2id (pwdlib).
- Sessão JWT de 30 minutos em cookie `HttpOnly`/`SameSite=Lax` (`Secure` em produção); nenhum token em `localStorage`.
- Proteção CSRF por token vinculado à sessão e verificação de `Origin`; revogação no logout.
- Bloqueio de 15 minutos após 5 falhas por conta + origem, além de limites por conta e por origem.
- Autorização por papéis (owner, manager, editor) e isolamento por estabelecimento em todas as operações administrativas e no banco de dados.
- Content Security Policy com nonce, cabeçalhos de segurança e respostas administrativas sem cache.
- Validação com Pydantic, SQL parametrizado (SQLAlchemy), respostas de erro sem stack trace.
- Uploads validados por assinatura binária e tamanho; SVG e HTML recusados.

Em produção, o proxy reverso de borda deve terminar TLS e **sobrescrever** `X-Forwarded-For` (ver [ADR-0002](docs/decisions/0002-session-authentication.md)).

## Objetivo de Desenvolvimento Sustentável

ODS 8 — Trabalho Decente e Crescimento Econômico. Meta 8.3: incentivo ao empreendedorismo, à inovação e ao desenvolvimento das micro, pequenas e médias empresas. A plataforma oferece a pequenos negócios gastronômicos uma ferramenta digital de apresentação de produtos sem custo de desenvolvimento próprio.

## Status atual

Incrementos 1 (fundação e autenticação), 2 (categorias e produtos) e 3 (publicações audiovisuais) concluídos. Próximo: incremento 4 (cardápio público, QR Code e filtro por categorias). Ver [docs/roadmap.md](docs/roadmap.md).

A validação com o público externo (duas rodadas) será conduzida pelo estudante conforme [docs/validation.md](docs/validation.md).
