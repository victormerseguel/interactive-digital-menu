# ADR-0006 — Ambiente local com Docker Compose

- Situação: Aceita
- Data: 06/12/2026

## Contexto

O RNF03 exige um ambiente reproduzível em Windows, Linux e macOS. A máquina de desenvolvimento original já possui um PostgreSQL 17 nativo na porta 5432.

## Decisão

- `docker-compose.yml` define `db` (PostgreSQL 17), `storage` (Object Storage S3; SeaweedFS desde o [ADR-0008](0008-seaweedfs-development-storage.md)), `backend` e `frontend`.
- O PostgreSQL do Compose é publicado na porta **5433** do host para não conflitar com instalações locais.
- O desenvolvedor pode subir tudo com `docker compose up --build` ou apenas `db` e `storage`, executando backend e frontend nativamente (com recarga mais rápida).
- No macOS sem Docker Desktop, foi utilizado o Colima como runtime de containers, sem impacto nos arquivos do projeto.
- O bucket é criado e configurado pelo próprio backend na inicialização quando `S3_AUTO_CREATE_BUCKET=true` (somente em desenvolvimento e testes), o que dispensa ferramentas adicionais.

## Consequências

- Os mesmos serviços são usados na CI (GitHub Actions) para os testes de integração com PostgreSQL real.
