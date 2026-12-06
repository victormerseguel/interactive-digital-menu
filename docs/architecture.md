# Arquitetura

## Visão geral

Arquitetura cliente-servidor com comunicação REST (JSON sobre HTTP/HTTPS).

- **Frontend**: Next.js 15 (App Router), React 19, TypeScript estrito, Tailwind CSS 4.
- **Backend**: monólito modular em Python 3.12 + FastAPI, organizado em camadas inspiradas na Clean Architecture.
- **Banco de dados**: PostgreSQL 17.
- **Mídias**: Object Storage compatível com S3 (SeaweedFS em desenvolvimento, [ADR-0008](decisions/0008-seaweedfs-development-storage.md)).

O navegador fala somente com a origem do frontend. O Next.js encaminha `/api/*` para o FastAPI (rewrite), o que mantém cookies de sessão *same-origin* e dispensa CORS no fluxo normal ([ADR-0004](decisions/0004-same-origin-api-proxy.md)).

```mermaid
flowchart LR
    subgraph Browser["Navegador"]
        C[Consumidor<br/>/m/slug]
        A[Gestor<br/>/admin]
    end
    subgraph FE["Frontend — Next.js"]
        SSR[Páginas SSR/RSC]
        RW[Rewrite /api/* ]
    end
    subgraph BE["Backend — FastAPI"]
        P[Presentation<br/>rotas, schemas, deps]
        AP[Application<br/>casos de uso, autorização]
        D[Domain<br/>entidades, regras]
        I[Infrastructure<br/>SQLAlchemy, S3, JWT, Argon2]
    end
    DB[(PostgreSQL 17)]
    S3[(Object Storage S3)]

    C --> SSR
    A --> SSR
    C -- fetch --> RW
    A -- fetch + cookie --> RW
    SSR -- HTTP interno --> P
    RW --> P
    P --> AP --> D
    AP --> I
    I --> DB
    I --> S3
    C -- GET mídia --> S3
```

## Camadas do backend

| Camada | Pasta | Responsabilidade | Pode depender de |
|---|---|---|---|
| Presentation | `backend/app/presentation` | Rotas FastAPI, schemas Pydantic de entrada/saída, dependências de autenticação/CSRF, tradução de erros para HTTP | Application, Domain |
| Application | `backend/app/application` | Casos de uso, autorização por papel e estabelecimento, interfaces (Protocols) de repositórios, armazenamento, hash e tokens; Unit of Work | Domain |
| Domain | `backend/app/domain` | Entidades (dataclasses), enums, regras de negócio, exceções de domínio, política de permissões | — (somente biblioteca padrão) |
| Infrastructure | `backend/app/infrastructure` | Modelos ORM SQLAlchemy, repositórios, Unit of Work, cliente S3 (Boto3), JWT (PyJWT), Argon2id (pwdlib), configuração | Application, Domain |

A regra de dependência é verificada por teste automatizado (`tests/unit/test_architecture.py`): o domínio não importa FastAPI, SQLAlchemy, Boto3 ou Pydantic.

A composição (injeção das implementações concretas) ocorre em `app/presentation/dependencies.py` e `app/main.py`.

### Módulos de negócio

Cada camada contém um arquivo por módulo: `auth`, `restaurants`, `categories`, `products`, `publications` (inclui telas) e `media`. Funções públicas do cardápio ficam em `public_menu` na camada de aplicação.

## Frontend

```
frontend/src/
├── app/            # rotas (App Router): /, /login, /register, /admin/*, /m/[slug]
├── components/     # componentes de UI reutilizáveis (botões, campos, alertas)
├── features/       # módulos de funcionalidade: admin/*, public-menu/*
├── hooks/          # hooks compartilhados
├── services/       # cliente HTTP e chamadas à API
├── lib/            # utilitários puros (formatação monetária, contraste, tema)
└── types/          # contratos TypeScript da API
```

- O cardápio público é renderizado no servidor (primeira página do feed) e hidratado no cliente para a navegação.
- A área administrativa usa componentes cliente que chamam `/api/v1` com `credentials: "same-origin"` e o cabeçalho `X-CSRF-Token`.
- Tema por estabelecimento via variáveis CSS (`--brand-primary`, `--brand-accent`, `--brand-on-primary`) calculadas a partir das cores cadastradas, com contraste garantido.

## Modelo de dados

```mermaid
erDiagram
    RESTAURANTS ||--o{ USERS : "possui"
    RESTAURANTS ||--o{ CATEGORIES : "possui"
    RESTAURANTS ||--o{ PRODUCTS : "possui"
    RESTAURANTS ||--o{ MEDIA_ASSETS : "possui"
    RESTAURANTS ||--o{ PUBLICATIONS : "possui"
    CATEGORIES ||--o{ PRODUCTS : "agrupa"
    PRODUCTS ||--o| PUBLICATIONS : "é apresentado por"
    PUBLICATIONS ||--|{ PUBLICATION_SLIDES : "contém"
    MEDIA_ASSETS ||--o{ PUBLICATION_SLIDES : "é usada em"

    RESTAURANTS {
        uuid id PK
        string name
        string slug UK
        text description
        string logo_key FK
        string primary_color
        string accent_color
        char3 currency
        bool is_active
        timestamptz created_at
        timestamptz updated_at
    }
    USERS {
        uuid id PK
        uuid restaurant_id FK
        string name
        string email UK
        string password_hash
        enum role
        bool is_active
    }
    CATEGORIES {
        uuid id PK
        uuid restaurant_id FK
        string name
        text description
        int display_order
        bool is_active
    }
    PRODUCTS {
        uuid id PK
        uuid restaurant_id FK
        uuid category_id FK
        string name
        text description
        text ingredients
        text allergens
        text additional_info
        numeric_10_2 price
        bool is_available
        bool is_active
    }
    MEDIA_ASSETS {
        uuid id PK
        uuid restaurant_id FK
        string storage_key UK
        enum kind
        string mime_type
        bigint size_bytes
    }
    PUBLICATIONS {
        uuid id PK
        uuid restaurant_id FK
        uuid product_id FK "UK"
        int display_order
        bool is_active
    }
    PUBLICATION_SLIDES {
        uuid id PK
        uuid restaurant_id FK
        uuid publication_id FK
        enum content_type
        string media_key FK
        string mime_type
        string poster_key FK
        text alt_text
        text caption
        int display_order
    }
```

Tabelas técnicas auxiliares: `revoked_tokens` (revogação de sessões no logout) e `login_attempts` (limitação de tentativas de login).

Ajustes em relação ao modelo original, todos justificados em ADR:
- `media_assets`: registra cada upload para permitir verificação de propriedade, listagem, exclusão segura e chave estrangeira das telas para a mídia ([ADR-0005](decisions/0005-media-storage.md)).
- `publication_slides.poster_key`: imagem de capa opcional para vídeos (requisito de "exibir imagem de capa").
- `restaurants.accent_color`: cor de destaque opcional para a identidade visual (ex.: dourado do Mangaba).
- Em telas `text`, o campo `caption` contém o conteúdo textual.

Todas as datas são `timestamptz` em UTC; valores monetários usam `NUMERIC(10,2)`.

## Estratégia multi-tenant

O isolamento é aplicado em três níveis ([ADR-0003](decisions/0003-multi-tenant-integrity.md)):

1. **Contexto autenticado**: o `restaurant_id` vem sempre do usuário da sessão; nunca do corpo, da query ou do caminho da requisição.
2. **Aplicação**: todos os repositórios administrativos recebem o `restaurant_id` e filtram por ele; recurso de outro estabelecimento responde 404 (não revela existência).
3. **Banco de dados**: cada tabela de negócio possui `UNIQUE (restaurant_id, id)`, e os relacionamentos usam **chaves estrangeiras compostas** (`(restaurant_id, category_id) → categories(restaurant_id, id)` etc.). Um produto não pode apontar para a categoria de outro estabelecimento mesmo que a aplicação falhe.

## Autenticação e sessão

- Login com email e senha; verificação Argon2id; bloqueio de 15 minutos após 5 falhas por conta + IP (com limites complementares por conta e por IP).
- Sessão: JWT HS256 (30 min) em cookie `HttpOnly`; o JWT carrega `sub`, `rid`, `jti` e `csrf`.
- CSRF: cookie legível `csrf_token` + cabeçalho `X-CSRF-Token` comparado com a claim do JWT em métodos não seguros; verificação adicional de `Origin`.
- Logout grava o `jti` em `revoked_tokens`. A cada requisição o usuário é recarregado do banco (papel e situação sempre atuais).

Detalhes em [ADR-0002](decisions/0002-session-authentication.md).

## API REST

Prefixo `/api/v1`; documentação OpenAPI em `/api/docs` (desabilitada em produção por configuração). Erros seguem o formato:

```json
{ "error": { "code": "category_name_conflict", "message": "Já existe uma categoria com este nome.", "details": [] } }
```

| Método | Caminho | Descrição | Papéis |
|---|---|---|---|
| GET | `/health` | Health check (inclui banco) | público |
| POST | `/auth/register` | Cadastro de estabelecimento + owner (RF01) | público |
| POST | `/auth/login` | Login (RF02) | público |
| POST | `/auth/logout` | Logout com revogação | autenticado |
| GET | `/auth/me` | Sessão atual | autenticado |
| GET/PATCH | `/restaurant` | Estabelecimento autenticado (inclui `logo_media_id`) | GET todos; PATCH owner/manager (slug e `is_active` só owner) |
| GET | `/restaurant/stats` | Contagens do dashboard | todos |
| GET/POST | `/categories` | Listar/criar | GET todos; POST owner/manager |
| GET/PATCH/DELETE | `/categories/{id}` | Consultar/editar/excluir | owner/manager para escrita |
| PUT | `/categories/order` | Ordenar | owner/manager |
| GET/POST | `/products` | Listar (filtros `category_id`, `q`)/criar | GET todos; POST owner/manager |
| GET/PATCH/DELETE | `/products/{id}` | Consultar/editar/excluir | owner/manager para escrita |
| PATCH | `/products/{id}/availability` | Disponibilidade (RF06) | todos |
| GET/POST | `/media` | Listar (com indicação de uso)/enviar mídia (multipart, 413 acima do limite, 503 se o storage falhar) | todos |
| DELETE | `/media/{id}` | Excluir mídia não utilizada | owner/manager |
| GET/POST | `/publications` | Listar/criar (nasce inativa com tela `product_info`) | todos |
| GET/DELETE | `/publications/{id}` | Consultar/excluir | DELETE owner/manager |
| PUT | `/publications/order` | Ordenar publicações | todos |
| POST | `/publications/{id}/activate` e `/deactivate` | Visibilidade | todos |
| POST | `/publications/{id}/slides` | Criar tela | todos |
| PATCH/DELETE | `/publications/{id}/slides/{slide_id}` | Editar/excluir tela | DELETE owner/manager |
| PUT | `/publications/{id}/slides/order` | Ordenar telas | todos |
| GET | `/public/restaurants/{slug}` | Dados públicos e categorias visíveis | público |
| GET | `/public/restaurants/{slug}/feed` | Feed paginado (`category_id`, `offset`, `limit`) | público |

## Visibilidade pública

Uma publicação aparece no feed somente quando **estabelecimento, categoria, produto e publicação estão ativos**. Produtos indisponíveis continuam visíveis com alerta. A ordenação do feed é `publications.display_order`, desempate por `created_at`.

## Armazenamento de mídias

- Chave: `restaurants/{restaurant_id}/{yyyy}/{uuid}.{ext}`; binários nunca vão ao PostgreSQL.
- Bucket com leitura pública restrita ao prefixo `restaurants/` (chaves UUID não enumeráveis); escrita apenas pelo backend com credenciais do servidor.
- URL pública montada a partir de `MEDIA_PUBLIC_BASE_URL`.

Detalhes em [ADR-0005](decisions/0005-media-storage.md).

## Implantação

- `docker-compose.yml` sobe PostgreSQL, SeaweedFS (S3), backend e frontend para desenvolvimento e demonstração.
- Produção: imagens Docker do backend e do frontend atrás de um proxy com TLS; variáveis de ambiente para segredos; `APP_ENV=production` ativa cookies `Secure`, oculta OpenAPI e bloqueia seed de demonstração.
