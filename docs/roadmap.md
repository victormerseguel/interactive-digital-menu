# Roadmap

Situação real de implementação, atualizada ao final de cada incremento.

Legenda: ✅ concluído e verificado · 🚧 em andamento · ⏳ pendente · ⚠️ concluído com ressalva registrada

## Incremento 1 — Fundação e autenticação (`feature/project-foundation`)

| Item | Requisitos | Situação |
|---|---|---|
| Documentação inicial, ADRs e template de PR | — | ✅ |
| Inicialização do backend (FastAPI, camadas, configuração) | — | ✅ |
| Inicialização do frontend (Next.js 15, Tailwind 4, Vitest) | — | ✅ |
| Docker Compose (PostgreSQL 17, SeaweedFS S3, backend, frontend) | RNF03 | ⚠️ escrito e validado sintaticamente; execução local pendente (QEMU, exigido pelo Colima, não compila neste macOS Intel). Imagem do MinIO descontinuada e substituída ([ADR-0008](decisions/0008-seaweedfs-development-storage.md)) |
| Modelagem e migrations iniciais | todos | ✅ |
| Cadastro de estabelecimento (API e tela) | RF01 | ✅ |
| Autenticação, logout, sessão, limitação de tentativas (API e telas) | RF02, RNF01 | ✅ |
| Autorização por papéis e isolamento multi-tenant | RF02, RNF02 | ✅ |
| CI inicial | — | ⚠️ workflow versionado; primeira execução no GitHub depende de push (aguardando autorização) |

## Incremento 2 — Categorias e produtos (`feature/product-management`)

| Item | Requisitos | Situação |
|---|---|---|
| API de categorias | RF03 | ✅ |
| API de produtos e disponibilidade | RF04, RF05, RF06 | ✅ |
| Área administrativa (dashboard, configurações, categorias, produtos, formulários) | RF03–RF06 | ✅ (verificação visual em navegador prevista nos testes E2E da consolidação) |

## Incremento 3 — Publicações audiovisuais (`feature/publication-management`)

| Item | Requisitos | Situação |
|---|---|---|
| Upload e biblioteca de mídias | RF07, RNF02 | ✅ |
| Publicações e telas, ordenação, ativação | RF07 | ✅ |
| Editor administrativo com pré-visualização | RF07 | ✅ (verificação visual em navegador prevista nos testes E2E da consolidação) |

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
