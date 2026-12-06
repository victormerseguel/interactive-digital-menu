## Contexto

<!-- Situação ou problema que motivou a alteração. -->

## Objetivo

<!-- Resultado esperado com este Pull Request. -->

## Requisitos relacionados

<!-- Ex.: RF03, RNF02 -->

## Alterações realizadas

-

## Decisões técnicas

<!-- Decisões e alternativas consideradas; links para ADRs quando houver. -->

## Testes executados

<!-- Comandos executados e resultados reais (quantidade de testes, cobertura). -->

- [ ] Backend: `ruff check`, `ruff format --check`, `pytest`
- [ ] Frontend: `pnpm lint`, `pnpm typecheck`, `pnpm test`, `pnpm build`
- [ ] Migrations aplicadas em banco limpo

## Evidências

<!-- Links para execuções da CI, relatórios de cobertura, capturas de tela reais. -->

## Checklist de segurança

- [ ] Operações administrativas verificam papel e estabelecimento da sessão
- [ ] Nenhum `restaurant_id` aceito do cliente em operações administrativas
- [ ] Entradas validadas no backend (Pydantic)
- [ ] Nenhum SQL concatenado com entrada do usuário
- [ ] Nenhum HTML arbitrário renderizado
- [ ] Nenhum segredo, token ou senha em código, logs ou commits
- [ ] Uploads validados por tipo, tamanho e assinatura

## Checklist de acessibilidade

- [ ] Navegação por teclado e foco visível
- [ ] Nomes acessíveis e labels em controles e campos
- [ ] Contraste mínimo (4,5:1 texto, 3:1 componentes)
- [ ] Estados não dependem apenas de cor
- [ ] Alternativas a gestos
- [ ] `prefers-reduced-motion` respeitado

## Pontos de atenção

-

## Resultado da autorrevisão

<!-- Problemas encontrados na revisão do próprio código e como foram tratados. -->
