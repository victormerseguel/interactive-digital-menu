# ADR-0002 — Sessão por JWT em cookie HttpOnly com CSRF vinculado

- Situação: Aceita
- Data: 06/12/2026

## Contexto

O RNF01 exige JWT assinado com PyJWT, sessão de 30 minutos, cookies HttpOnly, proteção contra CSRF, revogação no logout, bloqueio após tentativas inválidas e nenhum token em `localStorage`.

## Decisão

- No login, o backend emite um JWT HS256 com as claims `sub` (usuário), `rid` (estabelecimento), `jti`, `csrf` (token aleatório), `iat` e `exp` (30 min).
- O JWT vai para o cookie `session` (`HttpOnly`, `SameSite=Lax`, `Path=/`, `Secure` quando `APP_ENV=production`).
- O token CSRF também vai para o cookie `csrf_token` (legível por JavaScript). O frontend o envia no cabeçalho `X-CSRF-Token`, e o backend compara o cabeçalho com a claim `csrf` do JWT em `POST`, `PUT`, `PATCH` e `DELETE` autenticados. Como o valor está dentro do JWT assinado, um atacante não consegue forjar o par cookie/cabeçalho.
- Requisições não seguras com cabeçalho `Origin` fora da lista permitida são recusadas (defesa em profundidade, inclusive para login e cadastro).
- Logout: o `jti` é inserido em `revoked_tokens` até sua expiração; os cookies são removidos.
- A cada requisição autenticada, o usuário e o estabelecimento são recarregados do banco. Desativação e mudança de papel têm efeito imediato.
- Limitação: a tabela `login_attempts` registra falhas. Com 5 falhas do mesmo email e IP em 15 minutos, novas tentativas para esse par são bloqueadas até 15 minutos após a última falha (HTTP 429). Há também um limite por IP (30 falhas / 15 min) contra *password spraying*.
- Respostas de login inválido são genéricas, e o hash é verificado mesmo quando o email não existe (tempo de resposta uniforme).

## Consequências

- Não há renovação silenciosa: após 30 minutos o gestor autentica novamente. A renovação deslizante fica registrada como evolução futura.
- A lista de revogação cresce de forma limitada; registros expirados são removidos de forma oportunista no logout.
- O IP de origem vem do socket. Atrás de proxy, `TRUSTED_PROXY_COUNT` define quantos saltos de `X-Forwarded-For` são confiáveis.
