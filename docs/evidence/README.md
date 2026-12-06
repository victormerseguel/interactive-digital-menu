# Evidências do desenvolvimento

Esta pasta organiza evidências **reais** do desenvolvimento. Nenhum arquivo aqui deve ser simulado ou editado para alterar resultados.

| Arquivo/pasta | Conteúdo |
|---|---|
| [commit-history.md](commit-history.md) | Principais commits extraídos do `git log` |
| [traceability-matrix.md](traceability-matrix.md) | Requisitos × implementação × testes × evidências |
| [test-runs.md](test-runs.md) | Registro das execuções locais de testes (data, comando, resultado) |
| `coverage/` | Resumos de cobertura exportados das execuções |
| `ci/` | Links e observações sobre execuções do GitHub Actions |
| `screenshots/` | Capturas reais da aplicação em execução |
| [issues-log.md](issues-log.md) | Problemas encontrados e correções implementadas |

Para regenerar a tabela de commits a partir do histórico:

```bash
git log --date=format:%d/%m/%Y --pretty=format:'| %h | %s | %ad |' main
```
