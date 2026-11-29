# Como ler cada análise

O script calcula; esta referência diz o que cada número significa, quando confiar e quando não. Limiares são de bolso, para lojas brasileiras de e-commerce B2C; ajuste quando o usuário trouxer o benchmark do setor dele.

## Antes de tudo: o tamanho da base

| Clientes compradores | O que dá para afirmar |
|---|---|
| < 200 | só o resumo da operação e a lista de clientes por segmento; coortes e afinidade são ilustrativos |
| 200 a 2.000 | RFM e coortes confiáveis; afinidade só para os 3 a 5 pares mais fortes; sazonalidade mensal precisa de 12 meses completos |
| > 2.000 | tudo; vale rodar sazonalidade por categoria (rode o script com `categories.csv`) |

Conta sem dados ou de teste (feed com "E2E", pedidos zerados, `ltv` 0 em todos): o dossiê vira um **relatório de prontidão** (o que precisa ser integrado para a skill funcionar) e diz isso na primeira frase.

## Operação em números

- **Receita de recompra** (`repeat_revenue_share`): < 20% é loja de aquisição (o CRM começa pela 2ª compra); 20 a 40% é o comum; > 40% é loja de relacionamento (o CRM protege Campeões e Fiéis).
- **Clientes com 2+ pedidos** (`repeat_buyer_rate`): < 15% em moda/casa é baixo; consumíveis (pet, beleza, suplementos) esperam > 30%.
- **Últimos 90 dias vs 90 anteriores**: queda > 15% em pedidos com clientes estáveis = ticket ou conversão caiu; queda em clientes = aquisição caiu. Diga qual.
- **Pedidos sem email nem telefone**: acima de 5% a base é inalcançável nessa proporção; registre como vazamento.
- **Pix vs cartão**: Pix alto (> 50%) com parcelamento baixo sugere ticket baixo e público sensível a preço; oferta de parcelamento não resolve, frete sim.
- **Status**: muito `PAYMENT_PENDING` (> 20% dos pedidos) = boleto/Pix expirando; é uma jornada (lembrete de pagamento), não um problema de CRM de base.

## RFM e segmentos

- **Ciclo de recompra C** `observed` vs `default`: com `default` (60 dias), diga no dossiê que os cortes de recência são premissa; antes de aceitar os 60, use o intervalo que o usuário declarar ou o padrão do tipo de operação (`../../shared/tipos-de-operacao.md`) com `--default-cycle-days`. Se a loja vende consumível e C saiu > 120 dias, desconfie: provavelmente há pedidos fora do e-commerce (CDP) ou a base é jovem.
- **Distribuição saudável**: Campeão 5 a 10% da base com 25 a 40% da receita; Novo 20 a 40%; Hibernando < 40%. Hibernando > 50% da base com receita histórica relevante = a loja comprou muita aquisição e não reteve; a oportunidade está em Em risco (antes que vire Hibernando), não em Hibernando.
- **`high_value_at_risk`**: poucos clientes, muita receita; vão para contato pessoal (WhatsApp), não para disparo em massa.
- **Leads sem compra** (`leads_without_purchase`): cadastro sem pedido. Se forem mais que os compradores, a loja tem captura (popup, app) mas não converte: jornada de boas-vindas é a oportunidade.
- Scores R/F/M médios por segmento servem para a skill de audiências montar filtros por faixa.

## Recompra e coortes

- `days_to_second_order` p25/p50/p75 define as janelas da jornada de 2ª compra: toque útil no p25, incentivo no p50, última chamada no p75. É o dado mais acionável do dossiê para lojas de aquisição.
- Coortes com `null` ainda não maturaram; não compare. Tendência: se as coortes recentes recompram menos que as antigas em 90 dias, algo mudou (produto, frete, mix de aquisição); se recompram mais, o que a loja fez recentemente funcionou e deve virar jornada.
- Recompra em 180 dias < 10% em categoria que deveria repetir = problema de produto ou experiência, não de CRM; registre e não prometa reativação milagrosa.

## Produtos e categorias

- `category_method` sempre vai para o dossiê. Por marca ou heurística, as categorias são aproximadas; não baseie uma estratégia inteira nelas sem `categories.csv`.
- **Produtos de entrada** (mais comuns na 1ª compra) são a porta: as peças de aquisição e boas-vindas devem mostrá-los. **Produtos de recompra** são o motor da jornada de reposição.
- Produto no top 10 por pedidos mas fora do top 10 por receita = âncora de ticket baixo; combine com um par de afinidade para subir o ticket.

## Afinidade

- Leia **lift** primeiro (quanto acima do acaso), depois **confiança** (de quem compra A, quantos levam B), depois **suporte** (quantos pedidos). Lift < 1,2 é ruído. Lift alto com 3 pedidos também é ruído; exija `orders_together` ≥ 10 para uma campanha dedicada, ≥ 3 só para um bloco de "quem comprou também levou".
- Pares com confiança assimétrica (A→B 60%, B→A 10%) dizem a direção da oferta: quem comprou A recebe B, não o contrário.
- `multi_item_share` baixo (< 20%) significa que a loja vende um item por pedido; cross-sell precisa acontecer no pós-compra, não no carrinho.

## Sazonalidade

- Índice mensal com 1 ano só é fraco (um Black November inflado por uma campanha única parece sazonalidade). Com 2+ anos, confie.
- Mês corrente e primeiro mês parcial ficam de fora do índice por construção.
- Dia da semana e hora: use para o horário dos disparos. Pico de pedidos às 20 a 22h é típico de B2C; às 9 a 11h, de B2B. Se a hora de pico for 23h a 2h, `--order-tz-offset` provavelmente está errado (order_time já era local): rode de novo com 0.
- Cruze com `../../../shared/calendario-varejo-br.md`: um pico em maio é Dia das Mães; em junho, Namorados ou inverno (confira a categoria); em novembro, Black Friday. Um mês forte sem data do calendário é sazonalidade própria (coleção, clima, ciclo de consumo) e merece campanha própria.

## Estoque

- `stockout_with_demand`: SKUs com venda nos últimos N dias e saldo ≤ 0. Ordenados pela venda perdida estimada. É a lista para o time de compras e para "avise-me quando chegar".
- `idle_stock`: saldo > 0 sem venda na janela. `stock_value` só existe quando há preço de feed ou de pedido; a cobertura (`idle_value_coverage`) diz quanto da lista tem valor. Baixa cobertura = feed não casa com os SKUs da integração (ids diferentes); registre como lacuna.
- `unknown_quantity` alto = integração de estoque não sincroniza; não prometa nada que dependa de estoque.
- Feed `usable: false` (menos de 3 itens reais, itens de teste, inválidos): as skills de email não podem montar vitrine automática; diga isso.

## Funil e navegação

- `tracking_captures_cart: false` = o SDK não registra carrinho/checkout/compra; só pageview e produto. O funil de compra não existe no dado; a jornada de carrinho abandonado da Adstart depende disso. Vazamento número 1 a reportar.
- Taxas de bolso (sessão → produto 40 a 60%; produto → carrinho 8 a 15%; carrinho → checkout 40 a 60%; checkout → compra 50 a 70%). O `biggest_drop` é onde a campanha onsite ou o email entra.
- Top URLs com `utm_campaign` da própria Adstart mostram o que as campanhas estão trazendo; URLs de app/admin são tráfego interno e saem da leitura.
- Campanhas: abertura ponderada < 15% ou clique < 1% em base de e-commerce = problema de assunto/segmentação; bounce > 2% = lista suja (sunset antes de qualquer reativação em massa); reclamação > 0,1% = pressão de contato alta.
- Inventário de campanhas: anote o que falta entre as cinco jornadas básicas (boas-vindas, carrinho, pós-compra/rastreio, recompra, reativação). Jornadas pausadas contam como ausentes.

## Voz do cliente

- O tema mais frequente é a objeção que mais custa atendimento. Escolha do produto (tamanho em moda, compatibilidade em peças e eletrônicos, medida em casa) = guia de escolha nas peças e no PDP; frete/prazo = barra de benefícios com a regra real; confiança = prova social e selos.
- `weakest_bases` (nota mais baixa) são as respostas que a IA de atendimento dá pior: entrada direta para `adstart-knowledge-base-curator`.
- `promises` são as regras que as peças podem afirmar (frete grátis acima de X, Nx sem juros, prazo de troca). Se o script não achou nenhuma, as peças não podem prometer; peça ao usuário.
- Bases duplicadas (mesmo nome, conteúdos diferentes) confundem a IA; liste-as.

## O que o dossiê não pode afirmar

- Margem, custo de aquisição, ROI: só se o usuário informar.
- Receita por canal de aquisição: só com GA4 conectado.
- Comportamento por categoria no site: `navigation_event_metrics` por URL dá uma aproximação; nada além.
- Atribuição de receita a campanhas: não há join entre `message_campaign_events` e pedidos no MCP.
