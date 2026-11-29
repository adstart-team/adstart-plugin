# Da causa raiz à melhoria de processo

Um review que termina em "os atendentes precisam ser mais rápidos" não muda nada. Termina em "o motivo PE1 é 34% do volume porque nenhuma jornada avisa que o pedido foi enviado; ligar a jornada de status corta 60% disso; dono CRM; 1 semana; medir WISMO ÷ contatos no próximo review" e aí muda. Esta referência é o caminho entre o sintoma e esse parágrafo.

## Sumário

1. Do sintoma à causa raiz
2. Playbook: sintoma → causa típica → melhoria → dono → skill → métrica
3. Card de melhoria (formato)
4. Estimar impacto
5. Ranquear
6. Plano de 30 dias
7. Quem executa o quê

## 1. Do sintoma à causa raiz

1. **Pareto primeiro**: os motivos que somam 80% do volume e os indicadores fora do crítico. O resto espera.
2. **Cinco porquês com dado**: "por que PE1 é 34%?" → "porque o cliente não sabe onde está o pedido" → "porque ninguém avisa" → `postPurchaseJourneys` vazio no MCP (confirmado) → "porque a jornada nunca foi ligada". Cada porquê precisa de um dado do MCP, do script ou da amostra; quando o dado não existe, o porquê é hipótese e fica marcado assim.
3. **Pessoa, processo ou informação**: a amostra de QA (`scorecard-qa.md`, seção 5) diz qual causa predomina em cada motivo. Treinamento só resolve "pessoa"; a maioria é processo ou informação.
4. **Uma melhoria por causa**, não por sintoma: dois sintomas com a mesma causa viram uma melhoria com dois indicadores.

## 2. Playbook

| # | Sintoma (dado) | Causa raiz típica | Melhoria | Dono | Skill do plugin | Métrica que prova |
|---|---|---|---|---|---|---|
| 1 | WISMO (PE1) > 20% dos contatos; `postPurchaseJourneys` vazio | ninguém avisa pago, enviado, saiu para entrega; prazo prometido no checkout não aparece depois | jornada de status de pedido por WhatsApp e email (uma audiência por status: aguardando pagamento, aprovado, despachado, entregue, cancelado; grafo 0 do journey-builder), com link de rastreio e prazo; base de rastreio com "onde achar o código" | CRM | `adstart-journey-builder`, `adstart-knowledge-base-curator` | WISMO ÷ contatos; taxa de contato |
| 2 | Atraso (PE2) alto; TMR de atraso > 24 h; derivação PE2 → TD2 | sem régua de atraso; atendente sem alçada para compensar; transportadora sem SLA | aviso proativo no D+1 do prazo com o que a loja faz; alçada escrita (frete de volta, cupom de desculpa dentro da política de oferta); SLA e reunião mensal com transportadora | logística + CX | `adstart-journey-builder` (régua), `adstart-offer-policy` (alçada) | TMR de PE2; cancelamentos derivados de atraso |
| 3 | Troca (TD1) com muitas mensagens; repetidos em TD1 | fluxo manual (foto, etiqueta, aprovação), política ilegível | autosserviço de troca (formulário ou portal), base com passo a passo e prazo de reembolso, logística reversa com etiqueta | CX + site | `adstart-knowledge-base-curator` | mensagens por ticket de TD1; TMR; repetidos |
| 4 | Cupom (PV5) sobe junto com campanha; sugestão pendente sobre cupom | base de promoção não criada antes do disparo; regras escondidas na peça | base de promoção **antes** do disparo (modelo da curadoria); regras na peça (mínimo, validade, exclusões); teste do cupom no checklist pré-ativação | CRM | `adstart-knowledge-base-curator`, `adstart-journey-builder` (checklist), `adstart-email-template` | PV5 por campanha |
| 5 | PE6 e PF3 (pago aguardando, boleto vencido) frequentes | sem jornada de pagamento pendente; email transacional sem link | jornada de pagamento pendente (lembrete com link e segunda via); base de "pagamento em análise" com prazo | CRM + financeiro | `adstart-journey-builder`, `adstart-knowledge-base-curator` | PE6 + PF3 ÷ contatos; conversão de pedidos pendentes |
| 6 | Pré-venda (PV2, PV3, PV4) > 25%; CSAT de PV baixo | PDP sem guia de medidas, calculadora de frete escondida, parcelamento não aparece | guia de medidas no PDP; barra de frete e parcelamento; base de tamanho por categoria; venda assistida com meta de conversão | produto + site | `adstart-onsite` (barra de frete), `adstart-knowledge-base-curator` | PV ÷ contatos; conversão de PV7 |
| 7 | Fora do horário > 35%; FRT p90 ruim de noite | sem IA fora do horário ou IA sem base de horário; sem mensagem automática com previsão | IA 24h com base de horário e canais e transbordo na abertura; mensagem automática com previsão real | atendimento | `adstart-knowledge-base-curator` (base de horário e de mensagens automáticas) | FRT fora do horário; abandono |
| 8 | Loops, não resposta, sugestões pendentes acumuladas | bases faltando ou internas misturadas; nenhuma regra de parada | separar internas; `mainRules` com gatilhos de transbordo em toda base de pós-venda; base de mensagens automáticas; aprovar sugestões no fluxo obrigatório | CX | `adstart-knowledge-base-curator` | não resposta; loops; contenção |
| 9 | Variância de nota de QA > 25 p.p.; mesma pergunta respondida de jeitos diferentes | sem playbook por motivo; políticas conflitantes entre bases | playbook por motivo (dados a pedir, resposta padrão, exceção, quando escalar) a partir das bases; macros no helpdesk; 30 min semanais lendo 3 conversas da amostra | supervisor de CX | `adstart-knowledge-base-curator` (a base é o playbook da IA; o humano usa a mesma) | variância; nota média |
| 10 | RO1 (Reclame Aqui, Procon) sem dono; resposta pública > 24 h | ninguém é dono do canal público; sem alçada | rotina diária com dono nomeado, SLA de 24 h, alçada de solução, resposta pública curta e solução no privado | líder de CX | — | índice de resposta; nota pública |
| 11 | MC1 (descadastro, "parem") sobe; `graphs[].checksOpenTicket` falso nas promocionais | promoção para quem tem ticket aberto; frequência acima do orçamento de toques | filtro `hasOpenTicket` nas campanhas promocionais; orçamento de 2 a 3 toques por semana; opt-out em uma mensagem | CRM | `adstart-journey-builder`, `adstart-crm-strategy` | MC1 ÷ contatos; descadastro por envio |
| 12 | Cancelamentos (TD2 derivado) sem motivo registrado | atendente não pergunta o porquê; sem oferta de retenção dentro da política | árvore de motivos de cancelamento (3 perguntas); oferta de retenção por motivo dentro de `ofertas-<slug>.md`; registro obrigatório | CX | `adstart-offer-policy` | cancelamentos revertidos; motivo registrado ≥ 95% |
| 13 | TD3 (defeito, errado, faltando) acima de 5% dos pedidos | separação, embalagem, fornecedor | checklist de conferência, foto na expedição, devolutiva ao fornecedor por SKU; atendimento só resolve rápido (troca sem exigir devolução abaixo de X) | operação | — | TD3 ÷ pedidos; TMR de TD3 |
| 14 | Aderência de registro < 80% | tags demais ou nenhuma; ninguém cobra | lista curta de motivos (a taxonomia), obrigatório no fechamento, relatório semanal | supervisor | — | aderência |

O playbook cobre o que se repete em toda loja; o que for específico da loja entra como linha nova, com o mesmo formato.

## 3. Card de melhoria

Uma por causa, neste formato, no relatório (seção 8) e, para as 5 primeiras, um parágrafo de raciocínio depois da tabela:

```
### M<n>. <nome curto da melhoria>
Problema: <sintoma com o número e a origem: "PE1 = 34% dos 1.820 contatos (metrics.md)">
Causa raiz: <com o dado que confirma: "nenhuma campanha ativa de status de pedido (MCP, 22/10)">
Mudança: <o que muda, em 2 a 4 linhas; o que a IA e o humano passam a fazer>
Dono: <CRM | logística | produto | site | financeiro | supervisor de CX | líder de CX>
Executa: <skill do plugin ou "fora do CRM">
Esforço: <baixo (dias) | médio (semanas) | alto (mês+)> · Dependências: <SDK, ERP, aprovação>
Impacto estimado: <contatos evitados/mês> × <custo por contato> = R$ <x>/mês · Premissas: <evitabilidade, adoção, custo>
Como medir: <indicador, corte, data do próximo review>
```

## 4. Estimar impacto

```
contatos_evitados_mes = contatos_do_motivo_por_mes × evitabilidade (sim 1,0 | parcial 0,5) × adocao (premissa 0,7 no 1º trimestre)
valor_mes = contatos_evitados_mes × custo_por_contato (informado, ou premissa: R$ 12 humano, R$ 8 email, R$ 40 Reclame Aqui)
```

Acrescente receita só quando houver dado: PV7 convertido × ticket médio (dossiê seção 3), cancelamentos revertidos × ticket médio, cliente com reclamação resolvida que recomprou (coortes, se o dossiê tiver). Sem dado, escreva "receita: não estimada".

Período menor que um mês: escale para 30 dias e diga. Modo A: não há contatos; o impacto sai qualitativo ("evita a falha X em toda conversa sobre Y") e a estimativa fica para quando houver exportação.

## 5. Ranquear

Pontue impacto (1 a 5: valor mensal ou, no modo A, alcance da falha) e esforço (1 a 5). Ordem = impacto ÷ esforço, desempate por "resolve erro crítico" e por "destrava outra melhoria". Quick wins (impacto ≥ 3, esforço ≤ 2) sempre no topo: base de promoção, regra de transbordo, filtro `hasOpenTicket`, base de horário. Depois as que dependem de outro time, com a dependência escrita.

## 6. Plano de 30 dias

| Semana | Foco | Típico | Quem |
|---|---|---|---|
| 1 | Informação: bases | criar e corrigir as bases do passo 9 (promoções, transbordo, horário, mensagens automáticas, as de nota < 6 em motivo frequente); aprovar ou rejeitar sugestões no fluxo obrigatório | `adstart-knowledge-base-curator`, a pedido |
| 2 | Comunicação proativa | jornada de status de pedido e de pagamento pendente em rascunho; filtro `hasOpenTicket` nas promocionais | `adstart-journey-builder`, a pedido |
| 3 | Processo e pessoas | playbook por motivo, macros, alçadas escritas, rotina do canal público, devolutivas individuais | supervisor |
| 4 | Medir | rodar o script no período novo; comparar com este review; registrar no estado | esta skill |

## 7. Quem executa o quê

| Melhoria | Executa | Como pedir |
|---|---|---|
| base nova, atualização, encerramento, sugestão | `adstart-knowledge-base-curator` | "cria/atualiza as bases de `bases-propostas-<slug>-<periodo>.md` itens 1 a 4" |
| jornada de status, pagamento pendente, régua de atraso; filtro `hasOpenTicket` | `adstart-journey-builder` | "monta a jornada de status de pedido do brief X" |
| barra de frete, aviso de prazo no site | `adstart-onsite` | "cria a barra de frete grátis acima de R$ X" |
| regras do cupom na peça | `adstart-email-template`, `adstart-whatsapp-template` | "revisa o email da campanha X com as regras do cupom" |
| alçada de compensação, oferta de retenção | `adstart-offer-policy` | "define a alçada de compensação por atraso" |
| frequência e orçamento de toques | `adstart-crm-strategy` | "revisa as regras de frequência" |
| objeções e prova social a partir das conversas | `adstart-voice-of-customer` | "atualiza a voz do cliente com a exportação" |
| SDK, ERP, transportadora, PDP, autosserviço de troca, escala do time, helpdesk | fora do CRM | tarefa com dono e data no plano de 30 dias |
