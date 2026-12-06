# Requisitos — Cardápio Digital Interativo

Este documento registra os requisitos funcionais (RF) e não funcionais (RNF) do MVP, com identificadores estáveis para rastreabilidade acadêmica. A situação de implementação de cada item é mantida em [roadmap.md](roadmap.md) e na [matriz de rastreabilidade](evidence/traceability-matrix.md).

## Escopo

Plataforma web **multiestabelecimento** de cardápios digitais audiovisuais e interativos para restaurantes, cafés e pequenos estabelecimentos gastronômicos. O consumidor navega verticalmente entre produtos e horizontalmente entre os conteúdos de cada produto, numa experiência inspirada em Reels/Stories e restrita à navegação. Não há recursos de rede social.

O estabelecimento de referência para a demonstração acadêmica é o **Mangaba Brunch & Burger** (Portugal). Todos os dados de demonstração são **fictícios** e não representam cardápio, preços ou informações oficiais do estabelecimento.

### Escopo negativo (fora do MVP)

Pedidos, carrinho, pagamentos, delivery, reservas, avaliações, curtidas, comentários, seguidores, fidelidade, IA integrada, recomendações personalizadas, planos de assinatura, cobrança recorrente, analytics avançados, apps nativos, autenticação de consumidores, integrações com PDV e microserviços.

## Atores

| Ator | Descrição |
|---|---|
| Consumidor | Acessa o cardápio público pelo navegador, sem cadastro. |
| Owner (proprietário) | Usuário criado no cadastro do estabelecimento; possui todas as permissões. |
| Manager (gerente) | Gerencia o cardápio e a identidade visual do estabelecimento. |
| Editor | Produz e organiza o conteúdo audiovisual e altera a disponibilidade dos produtos. |

### Matriz de permissões (aprovada em 06/12/2026)

| Ação | owner | manager | editor |
|---|:-:|:-:|:-:|
| Ver dashboard, dados e QR Code | ✓ | ✓ | ✓ |
| Editar dados e identidade visual do estabelecimento | ✓ | ✓ | ✗ |
| Alterar slug / desativar o estabelecimento | ✓ | ✗ | ✗ |
| Gerenciar usuários (API básica) | ✓ | ✗ | ✗ |
| Categorias: criar, editar, ordenar, ativar/desativar, excluir | ✓ | ✓ | ✗ |
| Produtos: criar, editar, ativar/desativar, excluir | ✓ | ✓ | ✗ |
| Produtos: alterar disponibilidade | ✓ | ✓ | ✓ |
| Upload de mídias | ✓ | ✓ | ✓ |
| Publicações e telas: criar, editar, ordenar | ✓ | ✓ | ✓ |
| Publicações: ativar/desativar | ✓ | ✓ | ✓ |
| Publicações e telas: excluir | ✓ | ✓ | ✗ |

Todas as ações são restritas ao estabelecimento do usuário autenticado. O identificador do estabelecimento nunca é aceito do cliente em operações administrativas.

## Requisitos funcionais

### RF01 — Cadastro de estabelecimento (obrigatório)

Permitir o cadastro de um estabelecimento e de seu usuário proprietário inicial.

Critérios de aceitação:
- Valida nome, slug (minúsculas, números e hífens, 3–60 caracteres, palavras reservadas bloqueadas), nome do proprietário, email e senha (RNF01).
- Impede slug e email duplicados (resposta 409).
- Cria estabelecimento e proprietário na mesma transação; falha em qualquer etapa não deixa registros parciais.
- O proprietário é autenticado ao final do cadastro.

### RF02 — Autenticação administrativa (obrigatório)

Permitir acesso por email e senha à área administrativa.

Critérios de aceitação:
- Sessão segura por cookie HttpOnly contendo JWT assinado (RNF01).
- Logout revoga a sessão no servidor.
- Endpoint de sessão atual retorna usuário, papel e estabelecimento.
- Usuário inativo não autentica e sua sessão existente deixa de valer imediatamente. Estabelecimento inativo continua acessível na área administrativa (para ser reativado), mas não publica o cardápio.
- Toda operação administrativa usa o estabelecimento do usuário autenticado.

### RF03 — Cadastro e gerenciamento de categorias (obrigatório)

Criar, consultar, editar, ordenar e ativar/desativar categorias do estabelecimento autenticado.

Critérios de aceitação:
- Nome único dentro do estabelecimento (comparação sem diferenciar maiúsculas/minúsculas).
- Categorias inativas não aparecem no cardápio público.
- Ordenação por lista completa de identificadores.
- Exclusão bloqueada enquanto houver produtos associados.

### RF04 — Cadastro de produtos (obrigatório)

Cadastrar produtos com categoria, nome, descrição, ingredientes, alergênicos, preço e informações adicionais.

Critérios de aceitação:
- Preço decimal com duas casas, maior ou igual a zero (nunca `float`).
- A categoria deve pertencer ao mesmo estabelecimento (verificado na aplicação e por chave estrangeira composta).
- Alergênicos são informados pelo gestor; o sistema nunca os infere.

### RF05 — Edição de produtos (obrigatório)

Atualizar produtos e refletir as alterações no cardápio público.

Critérios de aceitação:
- As telas `product_info` leem os dados atuais do produto; não há cópia de preço, ingredientes ou alergênicos nas publicações.
- Produto inativo não é apresentado publicamente.

### RF06 — Controle de disponibilidade (obrigatório)

Alterar a disponibilidade de um produto.

Critérios de aceitação:
- Endpoint dedicado, permitido para owner, manager e editor.
- Produto indisponível permanece visível no cardápio com alerta textual explícito (não apenas cor).

### RF07 — Gerenciamento de publicações audiovisuais (obrigatório)

Criar e editar publicações associadas a produtos.

Critérios de aceitação:
- No máximo uma publicação por produto; produto do mesmo estabelecimento.
- Telas dos tipos `image`, `video`, `text` e `product_info`.
- Imagens e vídeos exigem mídia válida do próprio estabelecimento e texto alternativo.
- Telas `text` exigem conteúdo textual.
- Reordenação de telas e de publicações por controles acessíveis.
- Publicação nasce inativa e só pode ser ativada com pelo menos uma tela de imagem ou vídeo.
- Não é permitido remover a última tela audiovisual de uma publicação ativa.

### RF08 — Acesso público por QR Code (obrigatório)

Disponibilizar URL pública estável por estabelecimento e permitir gerar/baixar o QR Code correspondente.

Critérios de aceitação:
- URL no formato `/m/{slug}`.
- QR Code visualizável e baixável (PNG e SVG) na área administrativa.
- Estabelecimento inativo responde como inexistente (404).
- Nenhum cadastro, login ou instalação é exigido do consumidor.

### RF09 — Navegação bidimensional (obrigatório)

Critérios de aceitação:
- Eixo vertical alterna publicações; eixo horizontal alterna telas da publicação atual.
- Ao mudar de produto, a publicação começa na primeira tela.
- Indicadores de progresso e indicação textual da posição (ex.: "Tela 2 de 3").
- Gestos (CSS Scroll Snap), botões e teclado (setas, PageUp/PageDown, Home/End).
- Controles refletem os limites; sem navegação circular nem feed infinito.
- Vídeo: autoplay sem áudio quando permitido, controle de áudio e de reprodução, pausa fora da tela e apenas um vídeo em reprodução por vez; respeita `prefers-reduced-motion`.

### RF10 — Filtragem por categorias (desejável)

Filtrar as publicações do cardápio público por categoria. Implementado após os requisitos obrigatórios.

## Requisitos não funcionais

### RNF01 — Autenticação e segurança de credenciais

- Senha com no mínimo 12 caracteres (máximo 128).
- Hash Argon2id via pwdlib; nunca texto puro, MD5 ou SHA-1.
- JWT assinado (PyJWT, HS256) com duração de 30 minutos, `jti` único.
- Cookie `HttpOnly`, `SameSite=Lax`, `Secure` em produção; nenhum token em `localStorage`.
- Proteção CSRF por token vinculado à sessão (claim no JWT + cabeçalho `X-CSRF-Token`) e verificação de `Origin`.
- Logout grava o `jti` em lista de revogação.
- Bloqueio de 15 minutos após 5 tentativas inválidas para o par conta + origem (IP); limites complementares de 20 falhas por conta (qualquer origem) e 30 falhas por origem.
- Mensagens genéricas que não revelam a existência de contas no login.
- HTTPS em produção (terminação TLS no proxy/plataforma de hospedagem).

### RNF02 — Segurança da aplicação e proteção de dados

Referência: OWASP Top 10 (2021).
- Controle de acesso por papel e por estabelecimento em todas as operações administrativas; chaves estrangeiras compostas impedem relacionamentos entre estabelecimentos.
- Validação com Pydantic; SQL apenas via SQLAlchemy com parâmetros.
- Nenhum HTML arbitrário renderizado; React escapa conteúdo textual.
- Content Security Policy com nonce, CORS restrito às origens configuradas, cabeçalhos de segurança.
- Erros em produção sem stack trace; logs sem senhas ou tokens.
- Segredos somente por variáveis de ambiente.
- Uploads validados por tipo declarado, assinatura binária (magic bytes) e tamanho; SVG e HTML recusados; imagens reprocessadas (remoção de metadados EXIF).
- Limites de upload: imagens JPEG/PNG/WebP até 8 MB (reprocessadas para WebP, lado maior ≤ 1600 px); vídeos MP4/WebM até 50 MB.
- Coleta mínima de dados: apenas nome e email dos usuários administrativos; nenhum dado do consumidor.

### RNF03 — Desempenho e portabilidade

- Ambiente reproduzível em Windows, Linux e macOS via Docker Compose e variáveis de ambiente.
- Navegadores-alvo: versões estáveis de Chrome, Safari, Firefox e Edge.
- Meta: LCP ≤ 2,5 s em pelo menos 9 de 12 medições (390 × 844, 4 Mbps/1 Mbps/150 ms, CPU 4×, cache desabilitado, base de 20 produtos × 3 telas, mediana registrada, cold start avaliado separadamente). Procedimento em [testing.md](testing.md).
- Técnicas: renderização no servidor da primeira página do feed, carregamento incremental, `loading="lazy"` e `preload="none"` fora da tela, imagens reprocessadas em WebP, índices nas colunas de filtro e ordenação.

### RNF04 — Acessibilidade e inclusão

Referência: WCAG 2.2 nível AA (sem declaração de conformidade integral antes de auditoria).
- Contraste 4,5:1 (texto comum) e 3:1 (texto grande e componentes); o contraste do texto sobre a cor do estabelecimento é calculado automaticamente.
- Alvos de toque ≥ 44 × 44 px CSS; foco visível e ordem de foco coerente.
- Alternativas aos gestos (botões e teclado); posição atual anunciada por região `aria-live`.
- Texto alternativo obrigatório para imagens e vídeos; legenda textual opcional da tela.
- Controles de reprodução e áudio; `prefers-reduced-motion` desativa autoplay e animações.
- Suporte a zoom de texto de 200% sem perda de conteúdo.
- Estados comunicados por texto e ícone, não apenas por cor; mensagens de erro associadas aos campos.
