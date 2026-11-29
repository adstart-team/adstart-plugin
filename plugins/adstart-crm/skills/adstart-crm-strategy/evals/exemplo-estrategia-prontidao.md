# Estratégia de CRM: Loja Exemplo | T4 2026 (16/10 a 31/12/2026)

Gerada em 16/10/2026 por adstart-crm-strategy · a partir de `dossie-loja-exemplo.md` de 16/10/2026 · modo **prontidão** · status: **aguardando aprovação** (seção 10)

> Exemplo ilustrativo de uma estratégia em modo prontidão. A Loja Exemplo é fictícia: uma conta recém-conectada, sem pedidos, com feed de 1 item, estoque zerado e GA4 desconectado. Nenhum número de receita foi inventado; os números abaixo vêm do dossiê do exemplo ou são premissas do plugin, marcadas. Use a estrutura, não os números: os de uma loja de verdade vêm do dossiê dela.

## 1. Diagnóstico: onde está o dinheiro

Não há dinheiro a medir ainda: zero pedidos integrados (dossiê §2 e §3), portanto sem recompra, segmentos, ciclo C, afinidade ou sazonalidade. O que existe: 23 contatos, todos Leads, 21 só com telefone e 2 com email (§4); 20 sessões em 5 semanas sem evento de carrinho ou checkout, com o SDK instalado numa página institucional e não na loja (§9); 3 campanhas pausadas, duas delas de rastreio de pedido reaproveitáveis (§9); 44 bases de conhecimento (nota 5,3/10) que descrevem a loja e trazem as promessas dela (parcelamento sem juros, desconto no Pix, cupom de 1ª compra com código não preenchido, frete grátis por região sem valor) (§10). Entregabilidade: 3 envios no período, sem bounce nem reclamação, volume irrelevante (§9). Conclusão: o CRM deste período é integrar dado e deixar as jornadas prontas em rascunho para o dia em que os pedidos entrarem; o único canal utilizável hoje é WhatsApp.

## 2. Objetivos do período

| # | Objetivo | KPI | Baseline (origem) | Meta | Prazo | Como chegamos ao número |
|---|---|---|---|---|---|---|
| 1 | Integrar os pedidos e os itens da loja | linhas em `ecommerce_orders` | 0 (dossiê §2) | > 0 e dossiê refeito | 30/11/2026 | prontidão §11, item 1; destrava 7 das 9 seções |
| 2 | SDK com `add_to_cart`, `checkout` e `purchase` na loja | eventos no funil (§9) | 0 (dossiê §9) | os 3 eventos presentes em 30 dias de navegação | 15/12/2026 | prontidão §11, item 2 |
| 3 | Capturar email dos leads que só têm telefone | % de Leads com email | 2 de 23 = 8,7% (dossiê §4) | 50% dos 23 (premissa do plugin: opt-in por WhatsApp e popup) | 31/12/2026 | sem histórico; meta é linha de base |
| 4 | Jornadas básicas em rascunho, prontas para ativar | jornadas em rascunho na Adstart | 0 ativas, 2 de rastreio pausadas (dossiê §9) | pós-compra (rastreio) revisada + boas-vindas WhatsApp + carrinho em rascunho | 31/12/2026 | ordem de ativação, seção 4 |
| 5 | Bases de conhecimento coerentes para o atendimento com IA | duplicadas e placeholders | 2 pares duplicados, 3 placeholders, 5 bases internas de projeto misturadas às de atendimento (dossiê §10) | 0 duplicadas, 0 placeholders, bases internas separadas | 30/11/2026 | prontidão §11, item 6 |

## 3. Segmentos prioritários

| Ordem | Segmento | Clientes (§4) | Receita (§4) | Nota | Por quê |
|---|---|---|---|---|---|
| 1 | Lead | 23 (21 só telefone) | n/d | impacto 1 × esforço 3 × dados 2 = 6 | único segmento existente; captura de email é pré-requisito de tudo |
| — | Campeão, Fiel, Novo, Em risco, Hibernando | 0 (§4, confirmado pelo RFM nativo) | n/d | não pontuados | não existem sem pedidos; entram no dossiê seguinte |

## 4. Jornadas always-on

- **Boas-vindas (Lead) por WhatsApp** · ativar em nov/2026 · gatilho: novo cadastro (popup com tag "Popup: Botão de WhatsApp", §2) · E1 imediato WhatsApp (`isInBusinessHours`): promessa da loja + pedido do email ("quer receber o guia de escolha do produto por email?"); E2 D+3 email para quem deu email: guia de escolha do produto (objeção dominante, §10) · saída: 1ª compra ou fim de E2 · oferta: cupom de 1ª compra só depois de a loja preencher o código (§10, placeholder) · dependência: opt-in de WhatsApp (assumido pelo botão do popup; **confirmar com o usuário**) · KPI: % de leads com email (objetivo 3).
- **Pós-compra (rastreio)** · revisar em nov/2026 · as campanhas "Rastreio de pedido: 01 (Aprovado)" e "02 (Em transporte)" já existem pausadas (§9): acrescentar "Entregue D+0: cuidados com o produto (dúvida recorrente, §10)" e "D+7: avaliação" · bloqueada para ativação por: pedidos integrados (objetivo 1).
- **Carrinho abandonado** · rascunho em dez/2026 · bloqueada por: SDK com carrinho (objetivo 2) · E1 email 1 h sem cupom, E2 WhatsApp 24 h, E3 email 72 h.
- **2ª compra, Reposição, Reativação, Resgate, VIP, Sunset** · bloqueadas por: pedidos integrados e dossiê refeito com C observado (ou C = 60 dias como premissa). Reposição só se avalia com pedidos: o ciclo de recompra vem do dossiê, não de um palpite sobre a categoria.
- **Navegação abandonada** · bloqueada por: `product_viewed` em produtos reais (hoje os 2 eventos são no item de teste, §9).

### Ordem de ativação

| Mês | Jornadas | Pré-requisito | Dono |
|---|---|---|---|
| nov/2026 | Boas-vindas por WhatsApp; revisão do pós-compra (rascunho) | opt-in confirmado; limpeza das bases (objetivo 5) | usuário + `adstart-journey-builder` |
| dez/2026 | Carrinho (rascunho) | SDK com carrinho | time da loja |
| jan/2027 | refazer o dossiê e reescrever esta estratégia em modo operação | pedidos integrados | `adstart-business-360` |

## 5. Campanhas de calendário (esqueleto)

Não disponível: sem sazonalidade própria (§7) nem estoque (§8). As bases sugerem os picos prováveis da categoria, a confirmar com pedidos. No período restante de 2026, Black Friday (27/11) e Natal cairiam no calendário, mas sem catálogo real e sem base compradora não há campanha a planejar; registrar e não executar.

## 6. Mix de canal por etapa

Exceção à regra do plugin: **WhatsApp é E1** em boas-vindas, porque 21 dos 23 contatos só têm telefone (§4). Email entra como E2 após captura. SMS não entra (mesma base de telefone, custo sem ganho). Push: não há app confirmado (a base "Aplicativo da Loja" em §10 sugere que existe; **confirmar**).

## 7. Frequência e supressão

Orçamento: 1 WhatsApp promocional por semana (premissa do plugin), 2 a 3 toques/semana somando email quando houver. Supressões obrigatórias do plugin; acrescentar os clientes de atacado (CNPJ, §10) quando houver pedidos. Sunset não se aplica ainda.

## 8. KPIs e metas por segmento

| Segmento | Clientes | KPI | Baseline | Meta | Premissa |
|---|---|---|---|---|---|
| Lead | 23 (§4) | % com email | 8,7% (§4) | 50% até 31/12 | opt-in por WhatsApp + popup; sem histórico |
| Lead | 23 | 1ª compra | 0 | linha de base | depende do objetivo 1 |

Saúde: bounce e reclamação sem baseline útil (3 envios); estabelecer após 500 envios.

## 9. Premissas

1. Conta sem pedidos; nenhum número de receita; metas são de prontidão.
2. Opt-in de WhatsApp dos 21 leads assumido pela tag de popup; não verificado.
3. Existência de app assumida como "não" até confirmação.
4. C, conversões e tetos de oferta não aplicados.

## 10. Aprovações pendentes

| Item | Decisão proposta | Quem aprova | Bloqueia |
|---|---|---|---|
| Opt-in de WhatsApp dos leads | usar para boas-vindas | usuário | jornada 1 |
| Cupom de 1ª compra | manter, preencher o código | usuário | E2 de boas-vindas |
| Separar as bases internas de projeto das de atendimento | sim | usuário | atendimento com IA |
| Integração dos pedidos e prazo | definir | usuário / time da Adstart | tudo o mais |

## 11. Próximos passos

1. `adstart-knowledge-base-curator` para as bases (objetivo 5).
2. `adstart-journey-builder` com o brief de boas-vindas por WhatsApp (rascunho, após aprovação).
3. `adstart-business-360` de novo quando houver pedidos; só então `adstart-offer-policy` e `adstart-campaign-calendar` têm com o que trabalhar.
