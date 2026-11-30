# Fontes de dados no MCP da Adstart

Mapa das capabilities que as skills deste plugin leem, com o que cada uma devolve e os quirks verificados em 16 out 2026 numa conta de teste (valem para o contrato do MCP, não para o conteúdo de uma loja). O `businessId` de toda chamada é o da loja resolvida em `lojas.md`. Todas as chamadas passam por `execute` do MCP da Adstart (Code Mode): `await tools.call_tool({ capabilityId, input })` e `return` só do que vai usar. Consulte `get_schema` do MCP da Adstart com `detail: "full"` quando precisar dos valores aceitos de um campo; o `detailed` não traz as definições.

**Nome das ferramentas.** As skills citam as ferramentas pelo nome curto: `list_businesses`, `search`, `get_schema` e `execute` do MCP da Adstart. O nome completo depende de como o MCP foi conectado: com o MCP que vem no plugin, no Claude Code, é `mcp__plugin_adstart-crm_adstart__execute`; com o MCP adicionado à mão com o nome `adstart`, é `mcp__adstart__execute`; no Codex e nos conectores do navegador, segue o nome que a pessoa deu. Use a que estiver disponível. Se as duas estiverem, prefira a do plugin.

## Dois tipos de leitura

- **Queries** devolvem o resultado na hora (`list_*`, `get_*`, `preview_*`).
- **Resources** são exportações assíncronas em CSV: o `execute` devolve `{ requestId, status: "queued" }`; `check_resource({ requestId })` devolve `status` (`queued` → `processing` → `completed` | `failed`) e, quando `completed`, `downloadUrl` (S3 assinada, **expira em 10 minutos**) e `expiresAt`. Peça todas as exportações numa chamada, cheque todas numa segunda e baixe logo. Não inicie outra exportação enquanto uma está `queued`; o backend pede para reconsultar o mesmo `requestId`. Exportações `failed` trazem `errorMessage` (ex.: GA4 sem credencial).

## Datas

Todo `startDate`/`endDate` precisa ser ISO-8601 **UTC com `Z`** e milissegundos: `2026-09-01T03:00:00.000Z`. Brasília é UTC-3, então o dia local `2026-09-01` vai de `2026-09-01T03:00:00.000Z` a `2026-09-02T02:59:59.999Z`. Datas sem `Z` são rejeitadas antes de executar; o erro lista os campos.

```js
const utc = (ymd, endOfDay = false) => endOfDay ? `${ymd}T02:59:59.999Z`.replace(ymd, nextDay(ymd)) : `${ymd}T03:00:00.000Z`;
// mais simples: const start = "2024-01-01T03:00:00.000Z"; const end = new Date().toISOString();
```

## Tabela de fontes

| Fonte | Capability (tipo) | Input principal | Colunas / campos que importam | Quirks verificados |
|---|---|---|---|---|
| Pedidos | `ecommerce_orders` (resource) | `startDate`, `endDate`, `status?`, `limit?` (≤ 500000) | `order_id`, `order_time`, `status` (PAYMENT_PENDING, PAYMENT_APPROVED, INVOICED, DELIVERED, CANCELED, RETURNED, PARTIALLY_RETURNED), `order_origin`, `payment_method_name`, `installments`, `order_shipping_value`, `order_total_value`, `marketplace_name`, `user_email`, `user_phone`, `city`, `address_state` | nulos vêm como `\N`; `status: "PAYMENT_APPROVED"` no input filtra a família aprovada (inclui INVOICED e DELIVERED); sem agregados |
| Itens de pedido | `ecommerce_order_products` (resource) | idem + `orderId?`, `productId?`, `skuId?` | `order_id`, `order_time`, `order_status`, `ecommerce_product_id`, `ecommerce_product_sku_id`, `ecommerce_brand_id`, `product_name`, `quantity`, `unit_price`, `discount_value`, `paid_price` | **sem categoria**; `ecommerce_brand_id` é id, não nome |
| Clientes | `customers` (resource) | `updatedAfter?`, `limit?` | `id`, `full_name`, `email`, `phone`, `addresses` (JSON), `orders_amount`, `ltv`, `created_at` | `orders_amount` e `ltv` vieram 0 para todos no teste; sem RFM, sem última compra, sem opt-in |
| Feed de produtos | `list_product_feeds` (query) → `product_feed_items` (resource) ou `list_product_feed_items` (query, paginada, só ativos) | `feedId?`, `itemStatus?` (active, invalid, missing) | `item_id`, `title`, `availability` (IN_STOCK, OUT_OF_STOCK...), `price_amount`, `brand`, `item_status`, `validation_errors` | CSV sem categoria nem imagem; a query `list_product_feed_items` traz `imageLink`, `link`, `salePriceAmount`, `productType` e `googleProductCategory` (existem no contrato, mas podem vir `null`). O builder de email chama o preço promocional de `salePrice`, não `salePriceAmount` |
| Estoque | `list_product_inventory` (query) | `search?`, `productId?`, `platformSkuId?`, `page` (1-based), `recordsPerPage` (≤ 50) | `items[].platformSkuId`, `platformProductId`, `productName`, `skuName`, `skuStatus`, `availableQuantity` (null = desconhecido; pode ser negativo), `inventoryUpdatedAt`; `pagination.total` | não consulta o ERP em tempo real; pode devolver `total: 0` mesmo com integração ativa; cruze `platformSkuId` com `ecommerce_product_sku_id` dos itens (não é garantido) |
| Navegação (agregada) | `navigation_event_metrics` (resource) | `startDate`, `endDate`, `groupBy` (**só** `summary`, `event_type`, `url`, `utm_campaign`, `utm_source`), `eventTypes?`, `urlContains?`, `limit?` | `dimension_value`, `sessions_count`, `devices_count`, `pageviews_count`, `product_views_count`, `view_cart_count`, `add_to_cart_count`, `checkout_count`, `purchase_count` | não agrupa por dia/hora; tipos de evento vistos: page_viewed, product_viewed, time_on_page, scroll_depth_reached, popup_viewed/clicked/submitted, customer_identified (e, em lojas reais, add_to_cart, view_cart, checkout, purchase, search) |
| Navegação (crua) | `navigation_events` (resource) | idem, sem `groupBy` | `event_type`, `event_time`, `url`, `utm_*`, `session_id`, `device_id`, `event_params` (JSON) | pesado; só quando precisar de sazonalidade de tráfego por hora/dia |
| GA4 | `ga4_data` (resource) | `dimensions`, `metrics`, `dateRanges` (formato da Data API) | `row_json` por linha | falha com `No GA4 credentials found` quando o business não conectou o GA4 |
| Meta Ads | `meta_ads_data` (resource) | `level` (account/campaign/adset/ad), `fields`, `timeRange {since, until}` **ou** `datePreset` (exclusivos), `timeIncrement` (1 a 90, monthly, all_days), `breakdowns`, `action_attribution_windows`, `limit` | `source_account_id`, `result_json` (linha da Insights API; `actions`/`action_values` são listas `{action_type, value}`) | `failed: [ai-agent] No Meta Ads credentials found for this business` sem integração (verificado em 22 out 2026); formato de `result_json` não verificado |
| Google Ads | `google_ads_data` (resource) | `query` (GAQL), `pageSize` | `source_account_id`, `result_json` (linha GAQL; chaves camelCase ou snake_case; `cost_micros` ÷ 1.000.000 = R$) | `failed: [ai-agent] No Google Ads credentials found for this business` sem integração; formato não verificado |
| Campanhas | `list_message_campaigns` (query) | `statuses?` (active, paused, in-edition, deleted...), `scheduling?`, `campaignName?` | `id`, `name`, `status`, `trigger` (audience, cart, orderStatusChanged, unauthenticatedDevice), `scheduling`, `audienceId`, `firstSentAt` | sem paginação; sem `statuses` o total variou (106 vs 3) entre chamadas: **passe `statuses` sempre** |
| Métricas de campanha | `message_campaign_metrics` (resource) | `startDate`, `endDate`, `groupBy` (`campaign`, `campaign_day`, `campaign_event_type`, `campaign_day_event_type`), `messageCampaignId?` | `message_campaign_id`, `sent_messages`, `delivered_messages`, `opened_messages`, `clicked_messages`, `bounced_messages`, `complained_messages`, `unsubscribed_messages`, `*_rate` | email-first; nome da campanha vem de `list_message_campaigns` |
| Eventos de campanha | `message_campaign_events` (resource) | idem + `eventType?` | `type`, `customer_email`, `click_link`, `bounce_type`, `message_campaign_id`, `email_message_template_id`, `full_timestamp` | traz também eventos `whatsapp-*` (muitos sem `message_campaign_id`); `email_message_template_id` é a chave para fechar A/B; `full_timestamp` vem sem `Z` (tratar como UTC, por premissa) |
| Benchmark | `benchmark_snapshots` (resource) | `startDate`, `endDate` | `metric_key`, `dimension_type`, `dimension_value`, `p50_value_mean`, `p75_value_mean`, `p90_value_mean` | **sem métricas de email ou WhatsApp**; 22 `metric_key` verificados em 22 out 2026 (AOV, MER `ADSTART_ECOM_GLOBAL_ROAS`, `ADSTART_ECOM_MEDIA_PERCENTAGE`, CAC de novos e total, CPM/CPC/CTR/ROAS/custo por ação de Meta e Google, conversão e duração de sessão do GA4, `GOOGLE_SEARCH_CONSOLE_CTR`; lista em `skills/adstart-performance-review/references/fontes-por-area.md`); `dimension_type` só `sector` e um único `dimension_value` (o setor da loja); percentis ordenados por "melhor" (em CAC, p90 < p50) |
| Audiências | `list_audiences` (query) | — | `id`, `name`, `customersCount` | sem paginação |
| Tags | `list_customer_tags` (query) | — | `id`, `label`, `slug` | — |
| Catálogo de filtros | `get_audience_filter_catalog` (query) | `section?` (overview, customer, orders, events, engagement, lifecycle), `detailLevel?` | `filters[]` com `key`, `operators`, `examples`; `filterContract` | o filtro `rfm` (seção customer) aceita champion, loyal, potentialloyalist, new, promising, needsAttention, aboutToSleep, cantLooseThem, atRisk, hibernating; ver "Quirks do catálogo de audiências" abaixo |
| Preview de audiência | `preview_audience_customers` (query) | `filters` (AudienceFilters), `recordsPerPage` (≤ 20) | `total`, `customers[]` com `id, fullName, ordersAmount, ltv, ecommerceApprovedLtv, rfmCategory, customerTags` (sem email/telefone) | **é o único "agregado" nativo**: use para contar clientes por filtro (RFM nativo, comprou nos últimos N dias, estado etc.) sem exportar. `get_audience` traz `aggregationStatus` e `customersCount` |
| Bases de conhecimento | `list_knowledge_bases` (query), `get_knowledge_base_quality` (query), `list_knowledge_base_suggestions` (query) | — | `id`, `name`, `purpose`, `content`, `keywords`, `mainRules`, `exceptions`, `qualityHistory[]`; `overallScore`, `bases[].score` (na raiz, ver abaixo) | sem paginação; `content` pode ter milhares de caracteres: projete. `create_knowledge_base` exige `businessId` no input (ao contrário de `create_onsite_popup`) |
| CDP | `list_custom_objects`, `get_custom_object_schema`, `query_custom_object_records` (queries) | `objectApiName` | registros dos objetos da loja (ex.: pedidos_erp, pedidos_loja_fisica, leads) | quando a loja tem pedidos fora do e-commerce, eles vivem aqui, não em `ecommerce_orders` |
| Conversas de atendimento | **não existe** | — | — | só bases de conhecimento e templates WhatsApp; nenhuma inbox, ticket ou transcrição (reverificado em 22 out 2026: 66 capabilities; `hasOpenTicket` só como decisão de campanha, `chatTagId` só como nó; catálogo de audiências sem filtro de ticket). `skills/adstart-cx-review` analisa a exportação do helpdesk do usuário e, sem ela, a prontidão |

## Quirks verificados em 16 out 2026 (camadas 2 a 4)

Complementam a tabela acima com o que as skills de audiência, catálogo, voz do cliente, review, jornada e peças encontraram no mesmo business. Cada item tem a skill que o detalha.

### Catálogo de audiências (`get_audience_filter_catalog`, `preview_audience_customers`, `create_audience`)

- A relação `events` (`filterContract.eventRelation`, com `date`/`inLast`, `brand`, `searchTerm`) é **rejeitada pelo validador em todas as formas**, inclusive o exemplo do próprio catálogo. Só os filtros simples de evento (`added_to_cart`, `product_viewed`, `category_viewed`, `page_viewed`...) validam, e eles **não têm janela de tempo**.
- `rfm` com valor fora das 10 categorias é aceito em silêncio e devolve `total: 0`; confira a grafia antes de concluir que a loja não tem ninguém ali.
- Várias categorias RFM: Regra verificada em 16 out 2026 (retestada): com **até 2 categorias**, tanto um filtro `rfm` com `operator: "or"` e duas conditions quanto um grupo OR com dois filtros `rfm` funcionam; com **3 ou mais categorias, as duas formas derrubam o backend** ("Falha na chamada ao backend"). Portanto: no máximo 2 categorias RFM nativas por audiência; para 3 ou mais, crie audiências separadas (uma por par) ou use o RFM próprio do dossiê (`rfm_per_customer.json`) com filtros de recência/frequência. Ver `rfm-e-segmentos.md`.
- Relação `orders`: campo de produto direto (`productName`, `platformSkuId`...) é rejeitado; precisa da sub-relação `products` aninhada. Dentro da relação, `status` usa o valor normalizado (`approved`); o filtro simples `orderPlatformStatus` usa o valor bruto da plataforma (`Entregue`).
- `value` de condition é **sempre string** (`"2"`, `"true"`); número cru é rejeitado. Array interno de `filters` = grupo **OR**; itens do array externo = AND.
- `preview_audience_customers` devolve `{ total, customers: [{ id, fullName, ordersAmount, ltv, ecommerceApprovedLtv, rfmCategory, customerTags }] }`; `get_audience` devolve `aggregationStatus` (`READY` quando terminou) e `customersCount`. Não existe capability para apagar, renomear ou editar audiência.
- Detalhe em `skills/adstart-audience-builder/references/filtros-audiencia.md` e `skills/adstart-audience-explorer/references/filtros-catalogo.md`.

### Feed de produtos (`list_product_feed_items`)

- Campos por item: `itemId`, `title`, `link`, `imageLink`, `availability`, `priceAmount`, `salePriceAmount`, `brand`, `productType`, `googleProductCategory`, `status`. `productType` e `googleProductCategory` existem no contrato, mas podem vir `null`: use quando existirem, sem contar com categoria.
- O bloco `Products` do builder de email chama o preço promocional de `salePrice`; a query chama de `salePriceAmount`. Mantenha os dois nomes ao passar produtos de uma skill para outra (`skills/adstart-catalog-intel`).

### Bases de conhecimento

- Cada base de `list_knowledge_bases` e `get_knowledge_base` traz `qualityHistory[]` (`score`, `aiScore`, `issues[]`, `suggestions[]`, `dimensionScores` {clarity, consistency, completeness, actionability, examplesQuality}, `fieldsFilled`, `fieldsMissing`, `calculatedAt`), mais rico que `get_knowledge_base_quality`; use a última entrada.
- `get_knowledge_base_quality` devolve `{ overallScore, pendingCount, bases[] }` **na raiz**, não em `quality` como o schema diz: leia `r.quality || r`.
- Sugestões pendentes (`list_knowledge_base_suggestions`) têm `name` + `reason` (o "motivo de não resposta" da IA): é o sinal mais próximo de "conversa de atendimento" que o MCP oferece; o `content` costuma ser um esqueleto entre colchetes.
- `create_knowledge_base` exige `businessId` **no input**; `create_onsite_popup` rejeita `businessId` no input (o contexto injeta). `update_knowledge_base` exige `name` e `content`; não está documentado se campo opcional omitido é preservado: reenvie tudo.

### Métricas, eventos e benchmark (review)

- `benchmark_snapshots` **não tem métricas de email nem de WhatsApp** (só AOV, ROAS, CAC, custo por ação de Ads, conversão de sessão do GA4); `dimension_type` só `sector`. Os percentis são ordenados por "melhor": em métricas em que menor é melhor (CAC), `p90_value_mean` < `p50_value_mean`.
- `message_campaign_events` traz também eventos `whatsapp-*` (`origin: meta`), muitos sem `message_campaign_id`, e `email_message_template_id`, a chave para ligar variante a template num A/B. `click_link` pode vir embrulhado em `awstrack.me/L0/<url>`.
- As taxas do CSV de `message_campaign_metrics` são **frações** (0,5 = 50%). `account_timezone_*` só vem em `campaign_day`.
- `full_timestamp` vem como `YYYY-MM-DD HH:MM:SS` **sem `Z`**: trate como UTC por premissa e diga isso no review.

### Grafo de campanha (`get_message_campaign_graph`, `add_message_campaign_flow_node`)

- Edges reais: `{ fromNodeId, toNodeId, decisionEdgeValue: true | false | null }` (`null` em edges que saem de espera ou canal).
- Nós reais trazem `secondsToWait`/`waitConfig`, `booleanDecisionFilter` (+ `metadata` nos filtros `audience` e `hasCustomObjectRecord`), `*TemplateId` (`emailTemplateId`, `whatsappTemplateId`, `smsTemplateId`, `pushNotificationTemplateId`), `chatTagId`.
- `entryMode`, `cooldownDurationValue/Unit` e `utmConfig` existem no grafo, mas **não** no schema de `create_message_campaign_draft` nem de `update_message_campaign`: configure na interface.
- Shape de `edgeOptions` na criação **não verificado**; o inferido das edges reais é `{ decisionEdgeValue: true | false }`. Não existe `get_message_campaign`; leia o grafo. Detalhe em `skills/adstart-journey-builder/references/mcp-workflow.md`.

### Peças (email, WhatsApp, SMS, push, onsite)

- Builder de email (verificado criando templates): `{{cartLink}}` em URL de `Button` derruba a criação (`BACKEND_UNAVAILABLE`); `variables` enviadas na criação são ignoradas e no `update` são rejeitadas (`BACKEND_REJECTED`). Não há capability para apagar ou publicar template de email, nem para enviar email de teste: publicação é na interface.
- Não existe capability de cupons (criar, listar), de link curto nem de opt-out de SMS. Cupons são criados na plataforma de e-commerce; a Adstart só os comunica.
- Push: `badge` é aceito em `create_push_template`, mas `list_push_templates` não o devolve (devolve `icon` e `imageUrl`); confira após criar. Não há `update_*`/`delete_*` de push nem de SMS.
- WhatsApp: botões estáticos recebem UTM automática do backend (`utm_medium=whatsapp`, `utm_campaign`, `utm_content`); SMS e push **não** recebem UTM sozinhos. O `footer` de opt-out aparece em todos os templates listados, mas não é campo de entrada. Não há `update_*`/`delete_*` nem upload de mídia.
- Onsite: `create_onsite_popup` sem `businessId` no input; o backend sanitiza HTML e remove URLs não https (confira com `get_onsite_popup`). Sem capability de apagar popup nem de métricas por popup.

## Padrão de código para exportações

```js
// 1) disparar tudo
const start = "2024-01-01T03:00:00.000Z", end = new Date().toISOString();
const req = async (capabilityId, input) => { try { const r = await tools.call_tool({ capabilityId, input }); return { requestId: r.requestId, status: r.status }; } catch (e) { return { error: String(e.message || e) }; } };
return {
  orders: await req("ecommerce_orders", { startDate: start, endDate: end }),
  items: await req("ecommerce_order_products", { startDate: start, endDate: end }),
  customers: await req("customers", {}),
  feed: await req("product_feed_items", {}),
  nav_summary: await req("navigation_event_metrics", { startDate: start90, endDate: end, groupBy: "summary" }),
  nav_events: await req("navigation_event_metrics", { startDate: start90, endDate: end, groupBy: "event_type" }),
  nav_urls: await req("navigation_event_metrics", { startDate: start90, endDate: end, groupBy: "url", limit: 200 }),
  campaigns: await req("message_campaign_metrics", { startDate: start90, endDate: end, groupBy: "campaign" }),
};
```

```js
// 2) checar (repita até todos completed/failed; não dispare de novo)
const ids = { orders: "...", items: "...", customers: "...", feed: "..." };
const out = {};
for (const [k, requestId] of Object.entries(ids)) { const r = await tools.call_tool({ capabilityId: "check_resource", input: { requestId } }); out[k] = { status: r.status, url: r.downloadUrl, error: r.errorMessage }; }
return out;
```

Baixe cada `downloadUrl` para um arquivo na pasta de trabalho dentro dos 10 minutos (`scripts/download_exports.py` da skill business-360 faz isso para todas de uma vez).

## Padrão para listas grandes

```js
// estoque paginado (50 por página), devolvendo só o necessário
const items = []; let page = 1, total = 0;
do { const r = await tools.call_tool({ capabilityId: "list_product_inventory", input: { page, recordsPerPage: 50 } }); total = r.pagination.total; items.push(...r.items.map(i => ({ sku: i.platformSkuId, product: i.platformProductId, name: i.productName, variant: i.skuName, status: i.skuStatus, qty: i.availableQuantity, updatedAt: i.inventoryUpdatedAt }))); page++; } while (items.length < total && page <= 40);
return { total, items };
// acima de 2000 SKUs, faça mais de uma chamada com faixas de page.
```

```js
// bases de conhecimento projetadas
const r = await tools.call_tool({ capabilityId: "list_knowledge_bases", input: {} });
const q = await tools.call_tool({ capabilityId: "get_knowledge_base_quality", input: {} });
const score = Object.fromEntries((q.quality?.bases || []).map(b => [b.knowledgeBaseId, b.score]));
return (r.knowledgeBases || []).map(k => ({ id: k.id, name: k.name, purpose: k.purpose, keywords: k.keywords, content: (k.content || "").slice(0, 800), score: score[k.id] ?? null }));
```
