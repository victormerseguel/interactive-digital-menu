# Roadmap

Situação real de implementação, atualizada ao final de cada incremento.

Legenda: ✅ concluído e verificado · 🚧 em andamento · ⏳ pendente · ⚠️ concluído com ressalva registrada

## Incremento 1 — Fundação e autenticação (`feature/project-foundation`, `feature/authentication`)

| Item | Requisitos | Situação |
|---|---|---|
| Documentação inicial, ADRs e template de PR | — | ✅ |
| Inicialização do backend (FastAPI, camadas, configuração) | — | ⏳ |
| Inicialização do frontend (Next.js 15, Tailwind 4, Vitest) | — | ⏳ |
| Docker Compose (PostgreSQL 17, MinIO, backend, frontend) | RNF03 | ⏳ |
| Modelagem e migrations iniciais | todos | ⏳ |
| Cadastro de estabelecimento | RF01 | ⏳ |
| Autenticação, logout, sessão, limitação de tentativas | RF02, RNF01 | ⏳ |
| Autorização por papéis e isolamento multi-tenant | RF02, RNF02 | ⏳ |
| CI inicial | — | ⏳ |

## Incremento 2 — Categorias e produtos

| Item | Requisitos | Situação |
|---|---|---|
| API de categorias | RF03 | ⏳ |
| API de produtos e disponibilidade | RF04, RF05, RF06 | ⏳ |
| Área administrativa (layout, dashboard, configurações, formulários) | RF03–RF06 | ⏳ |

## Incremento 3 — Publicações audiovisuais

| Item | Requisitos | Situação |
|---|---|---|
| Upload e biblioteca de mídias | RF07, RNF02 | ⏳ |
| Publicações e telas, ordenação, ativação | RF07 | ⏳ |
| Editor administrativo com pré-visualização | RF07 | ⏳ |

## Incremento 4 — Experiência pública

| Item | Requisitos | Situação |
|---|---|---|
| URL pública e QR Code | RF08 | ⏳ |
| Tela de entrada e feed bidimensional | RF09 | ⏳ |
| Vídeos, informações detalhadas, alertas de disponibilidade | RF05, RF06, RF09 | ⏳ |
| Acessibilidade do feed | RNF04 | ⏳ |
| Filtragem por categorias | RF10 | ⏳ |

## Consolidação

| Item | Situação |
|---|---|
| Testes end-to-end (Playwright) | ⏳ |
| Revisão de segurança | ⏳ |
| Verificação de acessibilidade | ⏳ |
| Medição de desempenho (LCP) | ⏳ |
| Documentação final e preparação para implantação | ⏳ |
| Preparação das rodadas de validação externa | ⏳ |

## Após validação externa

Correções derivadas de feedbacks reais das rodadas 1 e 2 (ver [validation.md](validation.md)).
