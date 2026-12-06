# PR — Incremento 2: categorias e produtos

- Branch: `feature/product-management` → `main` (criada a partir de `feature/project-foundation`)
- Situação: integrado. [PR #2](https://github.com/victormerseguel/interactive-digital-menu/pull/2) com merge commit `b074903` (sem squash) em 06/12/2026.
- CI: ✅ no PR ([47693722511](https://github.com/victormerseguel/interactive-digital-menu/actions/runs/47693722511)) e na `main` após o merge ([47693926990](https://github.com/victormerseguel/interactive-digital-menu/actions/runs/47693926990)).

## Contexto

Com autenticação e isolamento prontos, os gestores precisam cadastrar o conteúdo base do cardápio.

## Objetivo

Gerenciamento de categorias e produtos, controle de disponibilidade e área administrativa correspondente.

## Requisitos relacionados

RF03, RF04, RF05, RF06, RNF02, RNF04.

## Alterações realizadas

- API: CRUD e ordenação de categorias; CRUD, filtros, busca e paginação de produtos; endpoint de disponibilidade; contagens do painel.
- Frontend: painel com indicadores, categorias (edição inline, ativação, exclusão confirmada, reordenação por botões), produtos (lista com filtros e paginação, formulário validado, switch de disponibilidade), configurações (identidade visual com pré-visualização e contraste, opções exclusivas do proprietário).

## Decisões técnicas

- Ordenação por lista completa de IDs (`PUT /categories/order`), validada contra os itens existentes do estabelecimento.
- Preços trafegam como string decimal (`"12.90"`) e são armazenados em `NUMERIC(10,2)`.
- Busca com escape de curingas `%` e `_` em `ILIKE`.
- Exclusão de categoria bloqueada se houver produtos. A opção indicada é desativar a categoria.

## Testes executados

- Backend: 198 testes (cobertura 96%), Ruff, auditoria.
- Frontend: 76 testes, lint, typecheck, build, auditoria.
- Manual: criação de categoria/produto e renderização das páginas administrativas pelo proxy.

## Checklist de segurança

- [x] Papéis verificados (editor: somente disponibilidade; testes `TestRoles`)
- [x] Isolamento: leitura, alteração, exclusão, reordenação com IDs alheios, mudança para categoria alheia e filtro por categoria alheia (`TestIsolation`)
- [x] Validação no backend (Pydantic + domínio)
- [x] SQL parametrizado; curingas escapados

## Checklist de acessibilidade

- [x] Reordenação por botões com nomes acessíveis e anúncio em região `aria-live`
- [x] Switch de disponibilidade com `role="switch"`, `aria-checked` e texto visível
- [x] Status com texto e forma (não só cor)
- [x] Tabela com `caption`, `th scope`
- [x] Confirmação com `<dialog>` nativo (foco preso e Esc)

## Pontos de atenção

- Verificação visual em navegador real prevista nos testes E2E (Playwright) da consolidação.
- `ProductsList` e as páginas wrapper não têm testes de componente dedicados.

## Resultado da autorrevisão

Um teste quebrou por consulta ambígua (`role="status"` duplicado entre o carregamento e a região `aria-live`) e foi ajustado. Nenhum defeito funcional foi encontrado nesta revisão.
