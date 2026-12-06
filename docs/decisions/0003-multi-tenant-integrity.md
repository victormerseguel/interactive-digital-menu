# ADR-0003 — Isolamento multi-tenant com chaves estrangeiras compostas

- Situação: Aceita
- Data: 06/12/2026

## Contexto

Vários estabelecimentos compartilham o mesmo banco. Um erro de filtro na aplicação não pode permitir relacionamentos ou acessos entre estabelecimentos (IDOR / Broken Access Control).

## Decisão

- Banco compartilhado com coluna `restaurant_id` em todas as tabelas de negócio.
- Cada tabela de negócio possui `UNIQUE (restaurant_id, id)`, e as relações usam FKs compostas:
  - `products (restaurant_id, category_id) → categories (restaurant_id, id)`
  - `publications (restaurant_id, product_id) → products (restaurant_id, id)`
  - `publication_slides (restaurant_id, publication_id) → publications (restaurant_id, id)`
  - `publication_slides (restaurant_id, media_key|poster_key) → media_assets (restaurant_id, storage_key)`
  - `restaurants (id, logo_key) → media_assets (restaurant_id, storage_key)`
- O `restaurant_id` das operações administrativas vem exclusivamente da sessão. Os repositórios exigem esse parâmetro.
- Acesso a recurso de outro estabelecimento retorna 404, sem confirmar a existência do recurso.
- Testes de integração específicos (`tests/integration/test_tenant_isolation.py`) verificam leitura, alteração, exclusão e relacionamento cruzado.

## Consequências

- Integridade garantida pelo banco mesmo diante de falhas na aplicação.
- Row Level Security do PostgreSQL foi considerada e adiada: acrescentaria complexidade de configuração de sessão sem ganho proporcional neste MVP.
