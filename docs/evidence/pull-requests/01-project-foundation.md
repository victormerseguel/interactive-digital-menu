# PR — Incremento 1: fundação e autenticação

- Branch: `feature/project-foundation` → `main`
- Situação: integrado. [PR #1](https://github.com/victormerseguel/interactive-digital-menu/pull/1) com merge commit `81a5763` (sem squash; commits individuais preservados) em 06/12/2026.
- CI: ✅ no PR ([47693319501](https://github.com/victormerseguel/interactive-digital-menu/actions/runs/47693319501)) e na `main` após o merge ([47693345368](https://github.com/victormerseguel/interactive-digital-menu/actions/runs/47693345368)). Detalhes em [`ci/github-actions.md`](../ci/github-actions.md).

## Contexto

Repositório continha apenas o README inicial. Era necessário estabelecer a base técnica do MVP e o acesso administrativo seguro antes das funcionalidades de cardápio.

## Objetivo

Entregar a fundação (documentação, frontend, backend, banco, Compose, CI) e os requisitos de cadastro e autenticação com isolamento entre estabelecimentos.

## Requisitos relacionados

RF01, RF02, RNF01, RNF02 (parcial), RNF03 (parcial), RNF04 (parcial).

## Alterações realizadas

- Documentação: requisitos com matriz de permissões aprovada, arquitetura com diagramas Mermaid, 7 ADRs, roadmap, roteiro de validação externa, estratégia de testes, matriz de rastreabilidade e evidências.
- Backend em camadas (domain/application/infrastructure/presentation) com regras de domínio de todas as entidades, modelo relacional com FKs compostas multi-tenant e migration inicial.
- Cadastro transacional, login, sessão JWT em cookie HttpOnly, CSRF vinculado à sessão, verificação de Origin, logout com revogação, bloqueio de tentativas, gestão básica de usuários e configurações do estabelecimento.
- Frontend Next.js 15 com tokens de design, CSP com nonce, telas de login e cadastro e layout administrativo com verificação de sessão no servidor.
- Docker Compose e Dockerfiles; workflow de CI com frontend, backend (PostgreSQL 17) e auditoria.

## Decisões técnicas

ADR-0001 a ADR-0007. Destaques: FKs compostas para integridade multi-tenant; CSRF por claim no JWT; proxy same-origin; limite de falhas por conta independente da origem (ver Pontos de atenção).

## Testes executados

- Backend: 170 testes (unitários + integração em PostgreSQL 17), cobertura 94,94%; Ruff; ciclo de migrations e `alembic check`; `pip-audit` sem vulnerabilidades.
- Frontend: 53 testes Vitest/RTL; ESLint; `tsc --noEmit`; `next build`; `pnpm audit` sem vulnerabilidades altas.
- Manual: cadastro, alteração e acesso ao painel pelo proxy do Next.js; redirecionamento sem sessão; CSP presente.

## Evidências

`docs/evidence/test-runs.md`, `docs/evidence/commit-history.md`, `docs/evidence/issues-log.md`.

## Checklist de segurança

- [x] Operações administrativas verificam papel e estabelecimento da sessão
- [x] Nenhum `restaurant_id` aceito do cliente (testado: campo extra → 422)
- [x] Entradas validadas no backend (Pydantic + regras de domínio)
- [x] Nenhum SQL concatenado com entrada do usuário
- [x] Nenhum HTML arbitrário renderizado
- [x] Nenhum segredo real versionado (`.env` ignorado; `.env.example` com valores de desenvolvimento)
- [ ] Uploads validados (incremento 3)

## Checklist de acessibilidade

- [x] Labels associados, `aria-invalid` e `aria-describedby` em erros
- [x] Foco visível global e link "Pular para o conteúdo"
- [x] Alertas com texto e ícone (não apenas cor)
- [x] Alvos com altura mínima de 44 px
- [x] `prefers-reduced-motion`
- [ ] Feed público (incremento 4)

## Pontos de atenção

- Docker Compose validado apenas sintaticamente (`docker compose config`). O runtime de containers ainda estava sendo instalado nesta data, e os testes usaram um cluster PostgreSQL 17 local temporário.
- O proxy do Next.js preserva um `X-Forwarded-For` enviado pelo cliente. Em produção, o proxy de borda deve sobrescrever esse cabeçalho (ADR-0002).
- A CI ainda não foi executada no GitHub (depende de push).

## Resultado da autorrevisão

Problemas encontrados e corrigidos antes do merge: FK circular na migration autogerada, contraste insuficiente com `#111111`, CSP com nonce incompatível com páginas estáticas, falsificação do endereço de origem no limite de login, vulnerabilidades no Pillow 12.3.0. Detalhes em `issues-log.md`.
