# ADR-0001 — Monorepo com monólito modular em camadas

- Situação: Aceita
- Data: 06/12/2026

## Contexto

O MVP tem uma equipe pequena e um domínio com seis módulos (autenticação, estabelecimentos, categorias, produtos, publicações e mídias). Microserviços estão fora do escopo.

## Decisão

- Monorepo simples com as pastas `frontend/` e `backend/`, sem ferramentas de orquestração de monorepo.
- O backend FastAPI é um monólito modular com as camadas Presentation, Application, Domain e Infrastructure.
- Entidades de domínio são `dataclasses` sem dependência de frameworks. Os modelos ORM ficam na infraestrutura e os repositórios convertem entre os dois.
- Uma Unit of Work (sessão SQLAlchemy por requisição) controla as transações dos casos de uso.
- O acesso ao banco é síncrono (SQLAlchemy 2 + psycopg 3). O FastAPI executa endpoints síncronos em *threadpool*, o que é suficiente para a carga esperada e simplifica o código.

## Consequências

- Regras de negócio testáveis sem banco de dados.
- Há algum código de mapeamento ORM ↔ entidade, aceito em troca do domínio independente.
- Um teste automatizado verifica que o domínio não importa bibliotecas de infraestrutura.
