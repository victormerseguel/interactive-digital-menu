# Validação com o público externo

Roteiro das duas rodadas de validação exigidas pela Experiência Prática III. **Os registros abaixo devem ser preenchidos somente com dados reais coletados com participantes externos.** Testes automatizados não substituem esta validação.

## Preparação

- Ambiente: cardápio público do estabelecimento demonstrativo (`/m/mangaba`) com o seed de demonstração carregado.
- Dispositivo: smartphone do participante ou dispositivo de teste (registrar modelo, sistema e navegador).
- Acesso: QR Code impresso ou exibido em tela, gerado em **Área administrativa → QR Code**.
- Materiais: cronômetro, este roteiro, termo de consentimento (sem coleta de dados pessoais além de perfil geral: faixa etária, familiaridade com smartphones).
- Orientação ao participante: "Estamos avaliando o cardápio, não você. Pense em voz alta. Não posso ajudar durante as tarefas, mas você pode desistir a qualquer momento."
- O avaliador **não** demonstra a interface antes das tarefas.

## Tarefas

| ID | Estado inicial | Objetivo | Resultado esperado | Tempo |
|---|---|---|---|---|
| T01 | Tela de entrada do cardápio | Iniciar a consulta dos produtos | Acessar o feed de forma autônoma | referência 15 s |
| T02 | Primeira publicação do feed | Localizar o Hambúrguer Artesanal e consultar suas informações detalhadas | Navegar verticalmente até o produto e horizontalmente até a tela de informações | máximo 60 s |
| T03 | Tela de informações do Hambúrguer Artesanal | Identificar o preço; verificar se contém leite; identificar a indisponibilidade; avançar para outro produto sem usar gestos | 12,90 EUR; leite entre os alergênicos; produto temporariamente indisponível; uso do controle alternativo | referência 45 s |

Pergunta de satisfação (escala 1–5, em que 1 = muito difícil e 5 = muito fácil):

> "Considerando sua experiência com o cardápio digital, como você avalia a facilidade de utilização da interface?"

## Critérios de aceitação

| Dimensão | Critério |
|---|---|
| Usabilidade | 100% de conclusão autônoma (3 de 3 tarefas sem auxílio direto) |
| Eficiência | T02 concluída corretamente em até 60 s |
| Satisfação | Nota mínima 4 |
| Acessibilidade | Nenhuma falha crítica que impeça consulta, interpretação ou navegação |

## Definições para registro

- **Concluída**: objetivo atingido sem ajuda do avaliador.
- **Concluída com ajuda**: o avaliador precisou orientar. Não conta como autônoma.
- **Erro**: ação que afasta o participante do objetivo (ex.: abrir produto errado e não perceber).
- **Hesitação**: pausa > 5 s sem ação ou verbalização de dúvida.

---

## Rodada 1

- Data: ___/___/______
- Versão avaliada (commit SHA): _______
- Avaliador: _______

### Participantes

| Código | Perfil (faixa etária, familiaridade com smartphone) | Dispositivo / navegador | Consentimento |
|---|---|---|---|
| P1 | | | ☐ |
| P2 | | | ☐ |

### Registro por tarefa

| Participante | Tarefa | Concluída (S/N/Com ajuda) | Tempo (s) | Erros | Hesitações | Ajuda prestada | Observações / falas |
|---|---|---|---|---|---|---|---|
| P1 | T01 | | | | | | |
| P1 | T02 | | | | | | |
| P1 | T03 | | | | | | |
| P2 | T01 | | | | | | |
| P2 | T02 | | | | | | |
| P2 | T03 | | | | | | |

### T03 — itens interpretados

| Participante | Preço identificado | Leite reconhecido | Indisponibilidade compreendida | Controle alternativo usado |
|---|---|---|---|---|
| P1 | ☐ | ☐ | ☐ | ☐ |
| P2 | ☐ | ☐ | ☐ | ☐ |

### Satisfação

| Participante | Nota (1–5) | Comentário |
|---|---|---|
| P1 | | |
| P2 | | |

### Problemas identificados

| ID | Descrição | Tarefa | Gravidade (crítica/alta/média/baixa) | Participantes afetados |
|---|---|---|---|---|
| R1-01 | | | | |

### Síntese da rodada 1

- Taxa de conclusão autônoma: ___
- Tempo de T02 (por participante): ___
- Média de satisfação: ___
- Falhas críticas de acessibilidade: ___

---

## Entre as rodadas — correções

| Problema (ID) | Alteração implementada | Commit | Pull Request | Testes de regressão executados |
|---|---|---|---|---|
| R1-01 | | | | |

---

## Rodada 2

- Data: ___/___/______
- Versão avaliada (commit SHA): _______
- Avaliador: _______

### Participantes

| Código | Perfil | Dispositivo / navegador | Participou da rodada 1? | Consentimento |
|---|---|---|---|---|
| P3 | | | | ☐ |
| P4 | | | | ☐ |

### Registro por tarefa

| Participante | Tarefa | Concluída (S/N/Com ajuda) | Tempo (s) | Erros | Hesitações | Ajuda prestada | Observações / falas |
|---|---|---|---|---|---|---|---|
| P3 | T01 | | | | | | |
| P3 | T02 | | | | | | |
| P3 | T03 | | | | | | |
| P4 | T01 | | | | | | |
| P4 | T02 | | | | | | |
| P4 | T03 | | | | | | |

### T03 — itens interpretados

| Participante | Preço identificado | Leite reconhecido | Indisponibilidade compreendida | Controle alternativo usado |
|---|---|---|---|---|
| P3 | ☐ | ☐ | ☐ | ☐ |
| P4 | ☐ | ☐ | ☐ | ☐ |

### Satisfação

| Participante | Nota (1–5) | Comentário |
|---|---|---|
| P3 | | |
| P4 | | |

### Problemas identificados

| ID | Descrição | Tarefa | Gravidade | Participantes afetados |
|---|---|---|---|---|
| R2-01 | | | | |

---

## Comparação entre rodadas

| Indicador | Rodada 1 | Rodada 2 | Variação |
|---|---|---|---|
| Conclusão autônoma (%) | | | |
| Tempo médio T01 (s) | | | |
| Tempo médio T02 (s) | | | |
| Tempo médio T03 (s) | | | |
| Erros (total) | | | |
| Satisfação média | | | |
| Falhas críticas de acessibilidade | | | |

### Conclusões

<!-- Preencher após a rodada 2 com base exclusivamente nos dados registrados. -->
