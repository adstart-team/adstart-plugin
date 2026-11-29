# Fontes por área: que dado do MCP responde cada pergunta

Complementa `../../shared/mcp-fontes.md` (quirks gerais) com o recorte desta skill. Quando a fonte nativa falta, a escada de fontes (nativa → fallback → indisponível), com as frases para o relatório, está em `fallbacks.md`. Verificado em 22 out 2026 numa conta de teste.

## Mapa por área

| Área | Pergunta | Fonte principal | Campos que importam | Quando falta |
|---|---|---|---|---|
| Receita e pedidos | quanto vendeu, quantos pedidos, novos vs recorrentes, site vs marketplace, por estado | `ecommerce_orders` (resource; **sem filtro de status**, para ver pendentes e cancelados) | `order_time` (UTC), `status`, `order_total_value`, `order_shipping_value`, `order_origin`, `marketplace_name`, `user_email`, `address_state` | não há review sem pedidos: vira relatório de prontidão |
| Pagamento | aprovação por método, boleto não pago, cartão recusado, parcelamento | `ecommerce_orders` | `payment_method`, `payment_method_name`, `installments`, `status` (PAYMENT_PENDING, PAYMENT_APPROVED, INVOICED, DELIVERED, CANCELED, RETURNED, PARTIALLY_RETURNED) | motivo da recusa não existe: peça ao gateway |
| Frete e logística | frete ÷ ticket, % de frete grátis, estados caros | `ecommerce_orders` | `order_shipping_value`, `address_state`, `zip_code` | prazo e custo real de frete não existem: usuário |
| Ticket e mix | itens por pedido, preço médio, desconto, produtos que subiram e caíram | `ecommerce_order_products` (resource) | `order_id`, `product_name`, `ecommerce_product_sku_id`, `quantity`, `unit_price`, `discount_value`, `paid_price` | sem categoria (use `categories.csv` do dossiê se houver) |
| Produtos e estoque | ruptura com demanda, parados, feed fora de estoque | `list_product_inventory` (query, 50/página), `product_feed_items` (resource) + itens de pedido | `platformSkuId`, `availableQuantity` (null = desconhecido), `skuStatus`; feed: `item_id`, `availability`, `item_status`, `price_amount` | `total: 0` = integração sem estoque; sem custo nem data da última venda |
| Mídia paga: Meta | gasto, impressões, cliques, compras, receita atribuída, ROAS, CPA por campanha e por dia | `meta_ads_data` (resource, Insights API) | `level: "campaign"`, `fields`, `timeRange {since, until}`, `timeIncrement: "1"`; saída `result_json` por linha | `No Meta Ads credentials found`: pedir para conectar |
| Mídia paga: Google | idem por campanha e dia, tipo de campanha | `google_ads_data` (resource, GAQL) | `query` com `segments.date`, `campaign.*`, `metrics.cost_micros` (÷ 1.000.000), `metrics.conversions`, `metrics.conversions_value` | `No Google Ads credentials found` |
| Tráfego e canais | sessões, novos usuários, pedidos e receita por canal e por dia | `ga4_data` (resource, Data API) | dims `date`, `sessionDefaultChannelGroup`; metrics `sessions`, `newUsers`, `transactions`, `totalRevenue`; saída `row_json` | `No GA4 credentials found`: cair para `navigation_event_metrics` por `utm_source` (cobre só o SDK) |
| SEO | sessões e receita do canal orgânico, páginas de entrada orgânicas | `ga4_data` com `dimensionFilter` `sessionDefaultChannelGroup = "Organic Search"` e dim `landingPagePlusQueryString` | sessões, pedidos, receita por página de entrada | **não há Search Console no MCP** (só o benchmark `GOOGLE_SEARCH_CONSOLE_CTR`): peça a exportação ao usuário |
| Conversão / CRO | funil por etapa, por dia | `ga4_data` dims `date`; metrics `sessions`, `itemViewEvents`, `addToCarts`, `checkouts`, `ecommercePurchases`, `totalRevenue` | | fallback `navigation_event_metrics` `groupBy: summary` e `event_type` (uma exportação por período) |
| Dispositivo | mobile vs desktop | `ga4_data` dims `date`, `deviceCategory` | sessões, pedidos, receita | `navigation_events` traz `browser`/`os`, não dispositivo |
| CRM | campanhas ativas, enviados, abertura, clique, bounce por dia; receita vinda de email | `list_message_campaigns` (statuses explícitos), `message_campaign_metrics` (`groupBy: campaign_day`), GA4 canal Email, `navigation_event_metrics` por `utm_source` | | detalhe por campanha é da `adstart-campaign-review` |
| Base de clientes | tamanho, RFM, recompra | `dossie-<slug>.md` quando existir; senão `preview_audience_customers` com filtro `rfm` para contagens | | não refaça o dossiê aqui |
| Atendimento | o que o cliente pergunta e a IA não responde | `list_knowledge_base_suggestions` (`name`, `reason`), `get_knowledge_base_quality` | | não existem conversas no MCP |
| Benchmark | onde a loja está vs lojas do setor | `benchmark_snapshots` (resource) | ver tabela abaixo | sem email, WhatsApp, frete, aprovação de pagamento |

## Os 22 `metric_key` do benchmark (verificados em 22 out 2026)

Todos vêm com `dimension_type: sector` e um único `dimension_value` (o setor da loja, por exemplo `informatica`). Colunas: `p50_value_mean`, `p75_value_mean`, `p90_value_mean`, `average_value_mean`, `snapshots_count`, `range_start_date`, `range_end_date`. **Os percentis são ordenados por "melhor"**: em métricas em que menor é melhor, p90 < p50. Compare o valor da loja com o p50 e diga em qual faixa ela está (abaixo do p50 = pior que metade do setor; entre p50 e p75; acima do p75 = entre as 25% melhores).

| `metric_key` | O que é | Melhor é | Valor da loja para comparar |
|---|---|---|---|
| `ADSTART_ECOM_AOV` | ticket médio | maior | receita aprovada ÷ pedidos aprovados |
| `ADSTART_ECOM_GLOBAL_ROAS` | MER: receita total ÷ gasto total de mídia | maior | receita aprovada ÷ (gasto Meta + Google) |
| `ADSTART_ECOM_MEDIA_PERCENTAGE` | gasto de mídia ÷ receita | menor | (gasto Meta + Google) ÷ receita aprovada |
| `CAC_NEW_CUSTOMERS` | gasto ÷ clientes novos | menor | gasto ÷ compradores com 1º pedido no período |
| `CAC_TOTAL_CUSTOMERS` | gasto ÷ todos os compradores | menor | gasto ÷ compradores distintos no período |
| `FACEBOOK_CPM` / `FACEBOOK_CPC` / `FACEBOOK_CTR` | preço por mil exibições / por clique / % de clique no Meta | menor / menor / maior | de `meta_ads_data` |
| `FACEBOOK_ROAS` | ROAS que o Meta reporta | maior | `purchase_roas` ou receita de `action_values` purchase ÷ gasto |
| `FACEBOOK_COST_PER_ACTION_ADD_TO_CART` / `_INITIATE_CHECKOUT` / `_PURCHASE` | custo por carrinho / checkout / compra no Meta | menor | gasto ÷ `actions` do tipo |
| `GOOGLE_CPM` / `GOOGLE_CPC` / `GOOGLE_CTR` | idem no Google Ads | menor / menor / maior | de `google_ads_data` |
| `GOOGLE_CONVERSIONS_VALUE_BY_COST` | ROAS do Google Ads | maior | `conversions_value` ÷ custo |
| `GOOGLE_COST_PER_ADD_TO_CART` / `GOOGLE_COST_PER_PURCHASE` | custo por carrinho / compra no Google | menor | precisa de conversões por tipo (segmentar por `segments.conversion_action_name`) |
| `GOOGLE_ANALYTICS_SESSION_CONVERSION_RATE` | pedidos ÷ sessões no GA4 | maior | `transactions` ÷ `sessions` |
| `GOOGLE_ANALYTICS_AVERAGE_PURCHASE_REVENUE` | receita média por compra no GA4 | maior | `totalRevenue` ÷ `transactions` |
| `GOOGLE_ANALYTICS_AVERAGE_SESSION_DURATION` | duração média da sessão | maior | metric `averageSessionDuration` |
| `GOOGLE_SEARCH_CONSOLE_CTR` | % de clique nos resultados do Google | maior | só com exportação do Search Console enviada pelo usuário |

Taxas no benchmark são frações quando a métrica é percentual (`ADSTART_ECOM_MEDIA_PERCENTAGE` p50 = 0,14 significa 14%); CTR pode vir em fração ou em percentual conforme a plataforma: confira a ordem de grandeza antes de comparar.

## Dimensões e métricas do GA4 que esta skill pede

| Arquivo | dimensions | metrics | Observação |
|---|---|---|---|
| `ga4_channels` | `date`, `sessionDefaultChannelGroup` | `sessions`, `newUsers`, `transactions`, `totalRevenue` | base da árvore de receita por canal |
| `ga4_funnel` | `date` | `sessions`, `itemViewEvents`, `addToCarts`, `checkouts`, `ecommercePurchases`, `totalRevenue` | se o GA4 rejeitar uma métrica, remova-a e registre |
| `ga4_devices` | `date`, `deviceCategory` | `sessions`, `transactions`, `totalRevenue` | |
| `ga4_landing_organic_A` / `_B` | `landingPagePlusQueryString` | `sessions`, `transactions`, `totalRevenue` | `dimensionFilter` canal = Organic Search; `limit: 200`; uma por período |
| `ga4_channels_yoy` | idem `ga4_channels` | idem | só quando há YoY |
| `ga4_sources` | `date`, `sessionSourceMedium`, `sessionCampaignName` | `sessions`, `transactions`, `totalRevenue`, `advertiserAdCost`, `advertiserAdClicks` | fallback de mídia por plataforma (Google, Meta, TikTok, Pinterest, outras); custo e cliques só com o GA4 vinculado ao Google Ads (ou importação de custo); se rejeitar, repita sem as duas últimas |

`date` do GA4 vem como `AAAAMMDD`. A receita do GA4 é a que a tag viu, não a dos pedidos: diferenças de 5 a 15% são normais; acima disso, a tag está perdendo compras (anote como achado de medição).

## Campos do Meta e query do Google que esta skill pede

Meta (`meta_ads_data`): `level: "campaign"`, `fields: ["campaign_id","campaign_name","objective","spend","impressions","clicks","inline_link_clicks","actions","action_values","purchase_roas"]`, `timeRange: { since, until }` cobrindo B até A, `timeIncrement: "1"` (uma linha por campanha por dia), `action_attribution_windows: ["7d_click","1d_view"]`. `actions`/`action_values` são listas `{ action_type, value }`; compras = `action_type` em {`purchase`, `omni_purchase`, `offsite_conversion.fb_pixel_purchase`}: use **um** deles (prefira `omni_purchase`, depois `purchase`) para não contar em dobro.

Google (`google_ads_data`): `query: "SELECT segments.date, campaign.id, campaign.name, campaign.status, campaign.advertising_channel_type, metrics.cost_micros, metrics.impressions, metrics.clicks, metrics.conversions, metrics.conversions_value FROM campaign WHERE segments.date BETWEEN '<B_inicio>' AND '<A_fim>' AND metrics.impressions > 0"`. `cost_micros ÷ 1.000.000` = reais. As chaves do JSON podem vir em camelCase (`costMicros`) ou snake_case; o script aceita as duas.

## O que não existe no MCP (e o que fazer)

| Falta | Impacto | Contorno |
|---|---|---|
| Search Console (consultas, cliques, posição) | SEO só pelo GA4 orgânico | pedir exportação ao usuário (CSV de Desempenho → Páginas e Consultas); comparar CTR com `GOOGLE_SEARCH_CONSOLE_CTR` |
| TikTok Ads, Pinterest Ads e outras mídias (só Meta e Google têm capability) | gasto e ROAS dessas plataformas cegos | GA4 por origem/mídia (`ga4_sources`) para sessões, pedidos e receita; gasto informado pelo usuário; pedir a integração à Adstart |
| Velocidade de página / Core Web Vitals | CRO técnico cego | pedir PageSpeed Insights da home, de uma PDP e do checkout |
| Custo de produto, margem | ganho e ponto de equilíbrio por premissa | perguntar a margem bruta média; padrão 40% declarado |
| Motivo da recusa de pagamento, taxas do gateway | aprovação sem causa | pedir relatório do gateway/antifraude |
| Conversas de atendimento | objeções só por sugestões pendentes das bases | `adstart-voice-of-customer` |
| Pedidos fora do e-commerce (loja física, ERP) | receita total incompleta | CDP (`list_custom_objects`) ou arquivo do usuário |
| Agregados nativos de pedidos | tudo é CSV + cálculo local | `scripts/analyze_performance.py` |
