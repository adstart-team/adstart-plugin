# Indicadores de atendimento: fórmulas, cortes e limiares de referência

Todo limiar aqui é **referência da skill** para e-commerce brasileiro de pequeno e médio porte com WhatsApp como canal principal, não um dado da loja nem do MCP (`benchmark_snapshots` não tem métricas de atendimento). No relatório, escreva "referência da skill" ao lado de cada comparação. Quando a loja tem SLA próprio ou meta escrita (estratégia, contrato com o time), a meta da loja substitui a referência.

## Sumário

1. Volume e mix
2. Velocidade
3. Resolução
4. Satisfação
5. IA de atendimento
6. Equipe
7. Custo e valor
8. Como calcular a partir da exportação e o que fazer quando falta coluna

Faixas: **bom / atenção / crítico**. Percentis: p50 é a mediana (metade dos casos abaixo), p90 é o que acontece com os 10% piores; a média esconde o p90 e por isso não entra sozinha.

## 1. Volume e mix

| Indicador | Fórmula | Bom | Atenção | Crítico | Leitura |
|---|---|---|---|---|---|
| Taxa de contato | contatos (sem ruído) ÷ pedidos aprovados do período | < 10% | 10 a 20% | > 20% | cada ponto percentual é volume que a operação gerou; compare entre meses, não entre lojas de verticais diferentes |
| Contatos evitáveis | (evitáveis "sim" + 0,5 × "parcial") ÷ contatos | < 30% | 30 a 50% | > 50% | é o tamanho da oportunidade de processo |
| WISMO | (PE1 + PE2) ÷ contatos | < 20% | 20 a 35% | > 35% | sem jornada de status, costuma ser o maior motivo |
| Pré-venda | PV ÷ contatos | — | — | — | alto = site e PDP não respondem (e oportunidade de venda assistida); reporte a conversão de PV7 quando houver pedido na sequência |
| Fora do horário | contatos abertos fora de `--hours`/`--days` ÷ contatos | < 20% | 20 a 35% | > 35% | acima de 35%, IA 24h com base de horário ou escala estendida |
| Repetidos | tickets repetidos (mesmo cliente, mesmo motivo, 7 dias) ÷ contatos | < 5% | 5 a 10% | > 10% | o cliente teve que voltar |
| Ruído | MC2 + MC3 ÷ linhas da exportação | — | — | — | reportar; auto-reply respondido pela IA é falha da IA |

## 2. Velocidade

Primeira resposta (FRT) é o tempo entre a abertura e a primeira resposta **humana ou da IA com conteúdo** (mensagem automática de "recebemos" não conta). Medir em tempo corrido e em tempo útil (dentro do horário); o relatório mostra os dois e diz qual usou na comparação.

| Indicador | Corte | Bom (p50 / p90) | Atenção | Crítico |
|---|---|---|---|---|
| FRT WhatsApp, chat, Instagram (em horário) | por canal | ≤ 5 min / ≤ 15 min | até 30 min p50 | > 1 h p50 |
| FRT email e formulário | por canal | ≤ 4 h úteis / ≤ 8 h | até 24 h | > 24 h |
| FRT Reclame Aqui e avaliações públicas | por canal | ≤ 24 h / ≤ 48 h | até 72 h | > 72 h |
| FRT da IA | `handled_by = ia` | ≤ 1 min | 1 a 5 min | > 5 min (integração) |
| Tempo de resolução (TMR) | por motivo | o SLA da `taxonomia-motivos.md` (pré-venda 1 h, WISMO 4 h, troca 24 h para instruções, atraso 24 h para posição) | 2 × SLA | > 3 × SLA |
| Backlog | tickets abertos há mais de 24 h sem resposta no fim do período | 0 | 1 a 5% do volume semanal | > 5% |

Leitura: p50 bom com p90 ruim é fila em horário de pico ou um canal esquecido; olhe FRT por hora do dia e por canal antes de concluir "falta gente".

## 3. Resolução

| Indicador | Fórmula | Bom | Atenção | Crítico |
|---|---|---|---|---|
| FCR (resolvido no primeiro contato) | tickets não reabertos e sem repetido em 7 dias ÷ tickets resolvidos; com `messages_count`, exigir também ≤ 4 mensagens (proxy, declarado) | ≥ 70% | 55 a 70% | < 55% |
| Reabertura | reabertos ÷ resolvidos | ≤ 5% | 5 a 10% | > 10% |
| Transbordo tardio | transbordos depois de ≥ 3 mensagens do cliente ou de pedido explícito de humano ÷ transbordos | ≤ 10% | 10 a 25% | > 25% |
| Derivação | tickets cujo motivo mudou para cancelamento ou reclamação (TD2, RO1 derivados) ÷ tickets do motivo de origem | — | — | — | atraso que vira cancelamento é custo de logística, não de atendimento |

## 4. Satisfação

| Indicador | Fórmula | Bom | Atenção | Crítico | Observação |
|---|---|---|---|---|---|
| CSAT | satisfeitos ÷ respondentes; satisfeito = ≥ 4 em escala de 5, ≥ 8 em escala de 10, ≥ 80 em 0 a 100, "sim/bom/ótimo" em texto | ≥ 85% | 75 a 85% | < 75% | só leia com taxa de resposta ≥ 15% e n ≥ 30; abaixo disso, "amostra insuficiente" |
| CSAT por atendente | idem, corte por `agent` | ≥ 85% | | < 75% | n ≥ 20 por atendente para comparar |
| CSAT por motivo | idem, corte por código | | | | motivo frequente com CSAT baixo é a primeira melhoria de processo |
| CSAT IA x humano | diferença em pontos percentuais | ≤ 10 p.p. | 10 a 20 | > 20 | IA muito abaixo = transborda tarde ou responde errado; IA muito acima com contenção alta = humano recebe só os casos difíceis (normal) |
| NPS de atendimento (se houver pesquisa) | promotores (9 a 10) − detratores (0 a 6) | ≥ 50 | 30 a 50 | < 30 | transacional, perguntado após o atendimento |
| Reclame Aqui (se houver) | índice de resposta; tempo médio; nota; índice de solução | 100%; ≤ 24 h; ≥ 8; ≥ 80% | | resposta < 90% ou nota < 7 | público: afeta conversão de PV6 ("é confiável?") |

## 5. IA de atendimento

| Indicador | Fórmula | Bom | Atenção | Crítico | Leitura |
|---|---|---|---|---|---|
| Contenção | atendidos pela IA sem transbordo ÷ atendidos pela IA (sem ruído) | 50 a 80% | 30 a 50% | < 30%, ou > 85% com CSAT da IA < 75% | abaixo: bases faltando; acima com CSAT baixo: segura caso que deveria passar |
| Não resposta (fallback) | respostas "não sei / vou encaminhar" sem motivo que justifique ÷ respostas da IA | ≤ 10% | 10 a 20% | > 20% | cada motivo de não resposta vira sugestão pendente na Adstart: cruze com `list_knowledge_base_suggestions` |
| Loops | conversas em que a IA repete a mesma resposta 2+ vezes ÷ conversas da IA | ≤ 2% | 2 a 5% | > 5% | regra de parada ausente; auto-reply |
| Alucinação | respostas com informação não ancorada na base (prazo, política, valor) na amostra | 0 | qualquer caso é crítico | | erro crítico no scorecard; vira item de base e, se recorrente, pausa da IA no motivo |
| Transbordo certo | transbordos nos gatilhos combinados (pedido de humano, reclamação, defeito, fora da base) ÷ casos com gatilho | ≥ 90% | 75 a 90% | < 75% | a regra de parada mora em `mainRules` |
| Motivos em que a IA perde | CSAT ou contenção por motivo, para `handled_by = ia` | | | | o motivo com pior resultado é o primeiro item de base |

## 6. Equipe

| Indicador | Fórmula | Bom | Atenção | Crítico |
|---|---|---|---|---|
| Nota de QA (scorecard) | média ponderada da amostra por atendente | ≥ 85% | 70 a 85% | < 70% por dois períodos |
| Erros críticos | conversas com erro crítico ÷ conversas lidas | 0 | 1 | ≥ 2 no período, ou qualquer um de LGPD |
| Aderência de registro | tickets com motivo ou tag válida ÷ tickets | ≥ 95% | 80 a 95% | < 80% (o Pareto fica cego) |
| Variância entre atendentes | maior nota − menor nota (n ≥ 8 cada) | ≤ 15 p.p. | 15 a 25 | > 25 (falta playbook, não talento) |
| Produtividade | conversas resolvidas por hora logada, por canal | sem referência fixa | | compare internamente e com o p90 de FRT: produtividade alta com FRT ruim é fila, não ritmo |

## 7. Custo e valor

- **Custo por contato humano** = custo mensal da equipe de atendimento ÷ contatos humanos do mês. Sem o custo informado, use a premissa da skill: **R$ 12 por contato humano** (WhatsApp e chat; email R$ 8; Reclame Aqui R$ 40 pelo tempo de gestão), declarada como premissa e substituível.
- **Valor de uma melhoria** = contatos evitados por mês × custo por contato + (quando houver dado) receita recuperada (PV7 convertido, cancelamentos evitados × ticket médio do dossiê). Contatos evitados = contatos do motivo × taxa de evitabilidade (sim = 100%, parcial = 50%) × adoção esperada (premissa: 70% no primeiro trimestre).
- **Custo de um transbordo tardio** = custo do contato humano + o custo de reputação que não se mede; reporte só o primeiro e diga isso.

## 8. Calcular a partir da exportação

O script faz tudo da tabela com as colunas que encontrar. O que cada indicador exige e o que acontece sem a coluna:

| Indicador | Exige | Sem a coluna |
|---|---|---|
| taxa de contato | `--orders` ou dossiê seção 3 | "não disponível: sem pedidos do período" |
| motivos, evitáveis, WISMO, pré x pós | `reason` ou (`subject` + `first_message`) | "não disponível: sem texto nem tag" |
| fora do horário, dia e hora | `opened_at` | nada do relatório funciona: peça a coluna |
| FRT | `first_response_at` | "não disponível"; em exportação por mensagem, agregue antes |
| TMR, backlog | `resolved_at` | "não disponível" |
| FCR, reabertura | `reopened` (ou `messages_count` para o proxy) | FCR só pelos repetidos, declarado como proxy fraco |
| contenção, transbordo | `handled_by` ou `agent` com nome do bot + `escalated` | "não disponível: sem marcação de IA" |
| CSAT | `csat` | "não disponível"; pedir a pesquisa |
| repetidos | `customer` | "não disponível" |

Quando um indicador sai "não disponível", o relatório diz qual coluna resolve e em qual ferramenta ela costuma estar (`fontes-e-extracao.md`, seção 2).
