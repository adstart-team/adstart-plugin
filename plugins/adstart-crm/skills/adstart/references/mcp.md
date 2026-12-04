# MCP da Adstart: como ler, exportar e agir

Quando ler: antes da primeira chamada ao MCP numa conversa, sempre que precisar de dados brutos (pedidos, itens, clientes, métricas, mídia, GA4, casos de atendimento) e antes de qualquer action (criar, alterar, pausar, excluir). Ativar e publicar não são actions da skill (seção 5).

## 1. Como chamar

Quatro ferramentas, citadas pelo nome curto (o nome completo depende de como o conector foi instalado; use a que estiver disponível):

- `list_businesses`: lojas do acesso (`id`, `name`, `websiteUrl`, `status`). Nunca invente um `businessId`.
- `search`: acha capabilities por termo ("audiência", "popup", "meta"). Use antes de presumir que algo não existe.
- `get_schema`: contrato de uma capability. Peça `detail: "full"` quando precisar dos valores aceitos de um campo; o nível `detailed` não traz as definições.
- `execute`: roda JavaScript (Code Mode) no contexto da loja. Dentro do código: `await tools.call_tool({ capabilityId, input })` e `return` do que vai usar.

Regras de chamada:

- **Projete o `return` sempre.** Catálogo do builder de email (~190 KB), `list_email_templates`, `list_knowledge_bases` (`content` com milhares de caracteres), popups e `list_message_campaigns` estouram a ferramenta. Devolva só os campos usados, corte texto com `slice`; em listas sem paginação, contagem e as 15 a 40 primeiras.
- **Uma chamada de `execute` por vez, nunca em paralelo.** Quatro `execute` simultâneos derrubaram o backend por 10 minutos (`BACKEND_UNAVAILABLE`, "Não foi possível validar o acesso").
- **No máximo ~10 exportações por `execute`.** Um bloco com ~30 `call_tool` estourou o tempo. Divida em blocos sequenciais.
- **Erro de tempo ou `BACKEND_UNAVAILABLE`:** espere um minuto e repita só o bloco que falhou. Exportação que já devolveu `requestId` não se dispara de novo; só se checa.
- **Cada `call_tool` dentro de `try`.** Uma capability que falha vira `{ error }` naquela chave e o resto segue.
- **Não há `fetch` nem `setTimeout` no `execute`, mas há `tools.fetch_url`**: lê o CSV de uma exportação concluída (até 20 MB) em blocos de ~1,5 MB, dentro do próprio `execute`. Agregue lá e devolva só números; o CSV nunca volta inteiro para a conversa (seção 4).
- **Paginação não é uniforme:** `list_cases`, `list_product_inventory` e `list_onsite_popups` começam na página 1; `list_threads` começa na 0. `list_thread_messages` usa cursor (`messages.nextCursor`).
- **`businessId` no input:** o contexto do `execute` injeta. Exceção: `create_knowledge_base` exige `businessId` no input; `create_onsite_popup` e as actions de popup o rejeitam.
- Não troque o nome de uma capability por um "parecido". Se falhar, confira com `search` e `get_schema`.

### Datas

Todo `startDate`/`endDate` de resource é ISO-8601 **UTC com `Z`** e milissegundos. Brasília é UTC-3: o dia local `2026-09-01` vai de `2026-09-01T03:00:00.000Z` a `2026-09-02T02:59:59.999Z`. Datas sem `Z` são rejeitadas antes de executar (o erro lista os campos). GA4 e Meta usam `AAAA-MM-DD` próprio (ver tabela).

```js
const z0 = ymd => `${ymd}T03:00:00.000Z`;                       // início do dia em Brasília
const z1 = ymd => { const d = new Date(`${ymd}T00:00:00Z`); d.setUTCDate(d.getUTCDate() + 1); return `${d.toISOString().slice(0, 10)}T02:59:59.999Z`; };
const daysAgo = n => new Date(Date.now() - n * 86400000).toISOString();
```

### Dois tipos de leitura

- **Queries** (`list_*`, `get_*`, `preview_*`) respondem na hora, dentro da conversa.
- **Resources** são exportações CSV assíncronas: devolvem `{ requestId, status: "queued" }`. `check_resource({ requestId })` devolve `status` (`queued`, `processing`, `completed` ou `failed`) e, quando `completed`, `downloadUrl` (URL assinada em `adstart-cdn.s3.sa-east-1.amazonaws.com`, **válida por 10 minutos**). `expiresAt` é a validade do arquivo (~24 h), não do link. `failed` traz `errorMessage`. Link vencido (HTTP 403): chame `check_resource` de novo no mesmo `requestId`; vem URL nova. `expired: true` = o arquivo venceu: dispare a exportação de novo. Não reinicie uma exportação que ainda está `queued`.

### Loja só com o dash

Muitas lojas têm só o dash (pedidos, mídia, GA4, benchmark). Descubra pelo MCP, **nunca perguntando**: (1) campo de produto do `list_businesses`, quando existir; (2) campanha, template, audiência, popup ou objeto próprio na CDP provam que tem CRM; (3) a primeira criação pedida: aceita prova que tem; recusada por permissão ou capability ausente prova que não (erro de formato não decide). Conta vazia não é conta sem CRM. O mesmo vale para o atendimento: `get_schema` com `unavailableCapabilityIds` contendo `list_cases` (flag `AI_SUPPORT` ausente) prova que a loja não usa a caixa de entrada da Adstart; disponível e vazio (`totalRecords: 0`, sem atendentes) é caixa de entrada sem uso ou helpdesk fora da Adstart. Sem CRM, análises de operação funcionam; peças, audiências, jornadas e bases não. Diga "A loja não tem o CRM da Adstart" uma vez, sem tratar como falha.

## 2. Mapa de capabilities por área

Tipo: Q = query, R = resource (CSV), A = action.

### Dados de e-commerce

| Capability | Tipo | Input | Campos que importam | Armadilhas |
|---|---|---|---|---|
| `ecommerce_orders` | R | `startDate`, `endDate`, `status?`, `limit?` (até 500000) | `order_id`, `order_time`, `status`, `order_total_value`, `order_shipping_value`, `order_origin`, `marketplace_name`, `payment_method_name`, `installments`, `user_email`, `user_phone`, `city`, `address_state`, `zip_code`; opcionais na v3: `coupon_code`, `utm_source`, `order_source_origin`, `platform_status`, `shipping_label` | status: PAYMENT_PENDING, PAYMENT_APPROVED, INVOICED, DELIVERED, CANCELED, RETURNED, PARTIALLY_RETURNED. `status: "PAYMENT_APPROVED"` no input traz a família aprovada (inclui INVOICED e DELIVERED). Para ver pendentes e cancelados, não filtre. Sem agregados |
| `ecommerce_order_products` | R | idem + `orderId?`, `productId?`, `skuId?` | `order_id`, `order_time`, `order_status`, `ecommerce_product_id`, `ecommerce_product_sku_id`, `ecommerce_brand_id`, `product_name`, `quantity`, `unit_price`, `discount_value`, `paid_price` | **sem categoria**; marca é id, não nome; `paid_price` tratado como preço unitário pago (premissa) |
| `list_product_feeds` | Q | — | `id`, `name`, `status`, `format`, `currency`, `updatedAt` | feed sem atualização há mais de 7 dias quebra vitrine |
| `list_product_feed_items` | Q | `feedId`, `page`, `recordsPerPage` (50), `search?` (id, título, descrição), `itemStatus?` | `itemId`, `title`, `link`, `imageLink`, `availability`, `priceAmount`, `salePriceAmount`, `brand`, `productType`, `googleProductCategory`, `status` | só itens ativos; `productType` e `googleProductCategory` podem vir `null`. Acima de 2.000 itens, chamadas por faixa de `page` |
| `get_product_feed_item` | Q | `feedId`, `itemId` | `item` ou `null` | — |
| `product_feed_items` | R | `feedId?`, `itemStatus?` (active, invalid, missing) | `item_id`, `title`, `availability`, `price_amount`, `brand`, `item_status`, `validation_errors` | CSV sem categoria nem imagem |
| `list_product_inventory` | Q | `page` (começa em 1), `recordsPerPage` (até 50), `search?`, `productId?`, `platformSkuId?` | `items[]`: `platformSkuId`, `platformProductId`, `productName`, `skuName`, `skuStatus`, `availableQuantity`, `inventoryUpdatedAt`; `pagination.total` | não consulta o ERP em tempo real; `availableQuantity` null = desconhecido, pode ser negativo; `total: 0` pode ocorrer com integração ativa; `platformSkuId` × `ecommerce_product_sku_id` não é casamento garantido |

| `get_ecommerce_connection` | Q | — | `ecommerce.platform` (ex.: `VTEX`, `SHOPIFY`, `NUVEMSHOP`, `MAGAZORD`), `id` | sem loja conectada responde "não encontrado". Nunca devolve credencial |
| `get_orders_by_platform_ids` | Q | `orderPlatformIds` (1 a 50, o número do pedido na plataforma) | `orders[]`: status, datas, pagamento, valores, frete, cupom, origem, UTMs, marketplace | sem documento, endereço nem contato. Id inexistente é ignorado em silêncio: confira quantos voltaram. Para período, `ecommerce_orders` |
| `list_product_recommendation_sales_performance` | Q | `since`, `until` (ISO UTC com `Z`; `until` exclusivo), `limit?` (até 100) | `metrics[]`: `platformProductId`, `revenue`, `quantity` (pagos, faturados ou entregues) | **sem nome nem imagem**: junte por `platformProductId` com `list_product_inventory` (`search`) e o feed. Ordena por receita: produto caro com 1 unidade pode liderar; para vitrine, reordene por quantidade |
| `list_product_feed_preview` | Q | `limit?` (até 8) | `feedId` (null = sem feed), `items[]` com título, imagem, preço, disponibilidade | só os 8 primeiros em ordem alfabética do primeiro feed: retrato rápido, não amostra representativa |

O builder de email chama o preço promocional de `salePrice`; a query do feed chama de `salePriceAmount`. Mantenha os dois nomes ao passar produtos para uma peça.

Pedidos fora do e-commerce (ERP, loja física, marketplace não integrado) vivem na CDP, não em `ecommerce_orders`.

### Clientes

| Capability | Tipo | Input | Campos | Armadilhas |
|---|---|---|---|---|
| `customers` | R | `updatedAfter?`, `limit?` | `id`, `full_name`, `email`, `phone`, `addresses` (JSON), `orders_amount`, `ltv`, `created_at` | `orders_amount` e `ltv` podem vir 0 para todos; sem RFM, última compra ou opt-in. Calcule a partir dos pedidos |
| `preview_audience_customers` | Q | `source: "customers"`, `filters`, `recordsPerPage` (até 20) | `total`, `customers[]` com `id`, `fullName`, `ordersAmount`, `ltv`, `ecommerceApprovedLtv`, `rfmCategory`, `customerTags` (sem email nem telefone) | **o único agregado nativo**: conta clientes por filtro sem exportar. Use `recordsPerPage: 1` para só contar |
| `list_customer_tags` | Q | — | `id`, `label`, `slug` (a chave da lista varia: `customerTags` ou `tags`) | — |
| `get_latest_rfm_analysis` | Q | — | `latestDailyRfmAnalysis`: `date`, `totalCustomers`, uma contagem por segmento e `analysisCategories.{segmento}` com `count`, `recency { lower, upper }` (datas da última compra), `frequency { lower, upper }` (pedidos), `monetary { lower, upper }` (R$) | loja sem análise responde "não encontrado" (use a forma por regras de `audiencias.md`). Faixas podem faltar num segmento |

RFM nativo numa chamada, com as faixas que definem cada segmento nesta loja:

```js
const a = (await tools.call_tool({ capabilityId: "get_latest_rfm_analysis", input: {} })).latestDailyRfmAnalysis;
const seg = Object.fromEntries(Object.entries(a.analysisCategories || {}).map(([k, v]) => [k, {
  n: v.count, ultimaCompra: v.recency ? [String(v.recency.lower).slice(0, 10), String(v.recency.upper).slice(0, 10)] : null,
  pedidos: v.frequency ? [v.frequency.lower, v.frequency.upper] : null, valor: v.monetary ? [v.monetary.lower, v.monetary.upper] : null }]));
return { data: a.date, total: a.totalCustomers, seg };
```

**Duas grafias.** A análise devolve as chaves `potentialLoyalist`, `needAttention` e `cantLoose`; o **filtro** `rfm` de audiência aceita `potentialloyalist`, `needsAttention` e `cantLooseThem` (as outras sete são iguais). Nunca passe uma chave da análise como `value` de filtro: valor errado devolve `total: 0` em silêncio. Tabela de filtros em `audiencias.md`.

### Navegação (SDK da Adstart)

| Capability | Tipo | Input | Campos | Armadilhas |
|---|---|---|---|---|
| `navigation_event_metrics` | R | `startDate`, `endDate`, `groupBy` (**só** `summary`, `event_type`, `url`, `utm_campaign`, `utm_source`), `eventTypes?`, `urlContains?`, `limit?` | `dimension_value`, `sessions_count`, `devices_count`, `pageviews_count`, `product_views_count`, `view_cart_count`, `add_to_cart_count`, `checkout_count`, `purchase_count` | não agrupa por dia nem hora: uma exportação por período. Cobre só o tráfego do SDK, sem canal |
| `navigation_events` | R | idem, sem `groupBy` | `event_type`, `event_time`, `url`, `utm_*`, `session_id`, `device_id`, `event_params` (JSON) | pesado; só para sazonalidade de tráfego por hora ou dia |

Tipos de evento: page_viewed, product_viewed, time_on_page, scroll_depth_reached, popup_viewed/clicked/submitted, customer_identified, add_to_cart, view_cart, checkout, purchase, search. Sem eventos de carrinho ou compra = SDK incompleto.

### Campanhas e métricas

| Capability | Tipo | Input | Campos | Armadilhas |
|---|---|---|---|---|
| `list_message_campaigns` | Q | `statuses`, `scheduling?`, `campaignName?` | `id`, `name`, `status`, `trigger` (audience, cart, orderStatusChanged, unauthenticatedDevice), `scheduling` (continuous, once, immediately), `audienceId`, `firstSentAt`, `createdAt` | **passe `statuses` sempre** (`active`, `paused`, `in-edition`; sem o campo o total variou de 106 para 3 no mesmo dia). `deleted` pode ser rejeitado: se precisar, chamada à parte. Sem paginação. Campanha `once` já enviada segue `active`: `scheduling` e `firstSentAt` separam jornada contínua de disparo passado |
| `get_message_campaign_graph` | Q | `messageCampaignId` | nós, edges, `publicationBlockers` | não existe `get_message_campaign`; leia o grafo. Até 15 grafos por `execute`. Detalhes do grafo em `jornadas.md` |
| `message_campaign_metrics` | R | `startDate`, `endDate`, `groupBy` (`campaign`, `campaign_day`, `campaign_event_type`, `campaign_day_event_type`), `messageCampaignId?`, `limit?` | `message_campaign_id`, `sent/delivered/opened/clicked/bounced/complained/unsubscribed_messages`, `*_rate`, `first_event_at`, `last_event_at`; `account_timezone_day/month/year` só em `campaign_day` | email-first. Taxas são **frações** (0,5 = 50%). Em `campaign_event_type` as taxas vêm 0: use a linha de `campaign`. Nome da campanha vem de `list_message_campaigns` |
| `message_campaign_events` | R | idem + `eventType?` (só `email-*`) | `type`, `customer_email`, `click_link`, `bounce_type`, `bounce_sub_type`, `complaint_type`, `origin` (`aws` = email, `meta` = WhatsApp), `message_campaign_id`, `email_message_template_id`, `full_timestamp` | traz também `whatsapp-sent/delivered/read/reacted`, muitos sem `message_campaign_id`; `email_message_template_id` liga variante a template no A/B; `click_link` pode vir embrulhado em `awstrack.me/L0/...`; `full_timestamp` sem `Z` (trate como UTC e diga que é premissa) |
| `get_business_message_insights` | Q | `since`, `until` (`AAAA-MM-DD`, inclusivos) | `insights`: `whatsappSpend`, `whatsappSentMessages`, `businessAttributedOrders`, `businessAttributedRevenue`, `returnOverInvestment`, `businessAttributedSalesOverWhatsappSentMessages`, `businessAttributedRevenueOverWhatsappSentMessages` | agregado da loja inteira, sem quebra por campanha. **Regra de atribuição da Adstart**, não a de clique em 7 dias de `analises.md`: diga qual usou. Tudo 0 = sem envio de WhatsApp no período, não erro |
| `get_message_campaign_flow_node_impact` | Q | `messageCampaignId` | `flowNodeImpacts[]` (pessoas que passaram por nó), `hasSimulatedTasks` | `hasSimulatedTasks: true` = inclui simulação (campanha em edição ou dry-run): não leia como alcance real. Nomeie os nós pelo grafo |
| `list_message_campaigns_by_audience` | Q | `audienceId` | `messageCampaigns[]`: `id`, `name`, `status`, `trigger`, `scheduling`, modo de entrada, datas | consulte antes de propor mudar ou substituir uma audiência |
| `get_message_campaign_priority_configuration` | Q | — | `priorityConfig { enabled, timeoutMinutes, groups[] }`, `campaigns[]` (contínuas) | `enabled: false` = sem prioridade: duas automações podem atingir o mesmo cliente no mesmo dia. Configurar é na interface |
| `get_business_utm_config` | Q | — | `utmConfig` (ativa, parâmetros com chave, valor e canais) | `null` = sem UTM padrão: links de email e push saem sem rastreio e a receita do CRM cai como direto no GA4 |
| `get_message_campaign_utm_context` | Q | `messageCampaignId`, `flowNodeId?` | `utmContext`: UTM do business, da campanha e do nó | a que vale no link é a mais específica; confira antes de concluir que falta UTM |
| `benchmark_snapshots` | R | `startDate`, `endDate` | `metric_key`, `dimension_type` (só `sector`), `dimension_value` (o setor da loja), `p50/p75/p90_value_mean`, `average_value_mean`, `snapshots_count` | **sem métricas de email ou WhatsApp**. Percentis ordenados por "melhor": onde menor é melhor (CAC, CPM), p90 é menor que p50 |

Os 22 `metric_key`: `ADSTART_ECOM_AOV`, `ADSTART_ECOM_GLOBAL_ROAS` (MER), `ADSTART_ECOM_MEDIA_PERCENTAGE`, `CAC_NEW_CUSTOMERS`, `CAC_TOTAL_CUSTOMERS`, `FACEBOOK_CPM/CPC/CTR/ROAS`, `FACEBOOK_COST_PER_ACTION_ADD_TO_CART/_INITIATE_CHECKOUT/_PURCHASE`, `GOOGLE_CPM/CPC/CTR`, `GOOGLE_CONVERSIONS_VALUE_BY_COST`, `GOOGLE_COST_PER_ADD_TO_CART`, `GOOGLE_COST_PER_PURCHASE`, `GOOGLE_ANALYTICS_SESSION_CONVERSION_RATE`, `GOOGLE_ANALYTICS_AVERAGE_PURCHASE_REVENUE`, `GOOGLE_ANALYTICS_AVERAGE_SESSION_DURATION`, `GOOGLE_SEARCH_CONSOLE_CTR`. Percentuais vêm em fração (MEDIA_PERCENTAGE p50 0,14 = 14%); CTR pode vir em fração ou percentual: confira a ordem de grandeza. Como ler a faixa (abaixo do p50, entre p50 e p75, acima do p75): `analises.md`.

### Templates por canal

| Capability | Tipo | O que importa | Armadilhas |
|---|---|---|---|
| `list_email_templates` | Q | `id`, `name`, `subject`, `preheader`, `status` (`published`, `draft`), `publishedAt`, `usesCartLink`, `alreadyUsedOnActiveCampaign` | resposta enorme, sem paginação: projete. `document` varia entre editor e builder |
| `get_email_template` | Q | `emailMessageTemplateId` → `emailMessageTemplate` com assunto, preheader, status, versão publicada, variáveis, `html`, `json`, uso em campanhas | HTML e JSON pesam: projete (corte o HTML ou extraia só o texto). É a fonte da voz real da marca e o estado a preservar antes de um `update` |
| `list_email_template_versions` | Q | `versions[]` com assunto, status, `html`, `json`, data | histórico para comparar ou voltar atrás: "restaurar" é um `update_email_template_from_builder_document` com o `json` da versão escolhida (só se for do builder) |
| `get_email_template_builder_catalog`, `create_email_template_from_builder_document`, `update_email_template_from_builder_document` | Q/A | builder de email | ver `email.md`. Não há capability para publicar, apagar ou enviar teste de email: é na interface |
| `list_whatsapp_templates`, `get_whatsapp_template` | Q | `id`, `name`, `body`, `category`/`templateCategory`, `bodyVariables[]`, `buttons[]`, `footer`, `templateStatus`, `staticFileData` | só `approved` pode ir para campanha; compare o status sem diferenciar maiúscula. Rejeição chega sem motivo |
| `get_whatsapp_template_creation_catalog`, `create_whatsapp_template_request`, `get_whatsapp_template_request` | Q/A | criação assíncrona com aprovação da Meta | ver `whatsapp-sms-push.md`. Não há update, delete nem upload de mídia |
| `list_sms_templates`, `create_sms_template` | Q/A | — | sem update nem delete; SMS não recebe UTM sozinho |
| `list_push_templates`, `create_push_template` | Q/A | **web push** (navegador); lista em `pushNotificationTemplates`, com `icon` e `imageUrl` | `badge` é aceito na criação mas não volta na lista; sem update nem delete; push não recebe UTM sozinho |
| `list_app_push_templates`, `get_app_push_template`, `create_app_push_template`, `update_app_push_template`, `duplicate_app_push_template` | Q/A | **app push** (aplicativo, flag `FIREBASE_CONFIGURATION`): `title` (até 100), `body` (até 1000), `variables[]` (`customerFirstName`, `cartLink`, `cdp`, com `order` e `fallback?`), `imageUrl`, `destination` | `update` **substitui**: `variables`, `imageUrl` e `destination` omitidos ficam vazios. Sem delete. Nenhuma das cinco envia push, nem de teste. Ver `whatsapp-sms-push.md` |

Botões estáticos de WhatsApp recebem UTM automática (`utm_medium=whatsapp`, `utm_campaign`, `utm_content`). Não existe capability de cupom (criar ou listar), link curto ou opt-out de SMS: cupom se cria na plataforma de e-commerce.

### Audiências e filtros

| Capability | Tipo | O que importa | Armadilhas |
|---|---|---|---|
| `list_audiences` | Q | `id`, `name`, `customersCount`, `aggregationStatus`, `source` | sem paginação |
| `get_audience` | Q | `aggregationStatus` (`READY` quando terminou), `customersCount` | audiência sem `READY` ainda calcula ou quebrou |
| `get_audience_filter_catalog` | Q | `section?` (overview, customer, orders, events, engagement, lifecycle), `detailLevel?` | catálogo e filtros válidos em `audiencias.md` |
| `list_event_audience_filter_options` | Q | `kind` (`events`, `categories`, `brands`), `eventType?`, `search?`, `limit?` | valores reais para filtros de evento (o que a loja rastreia, categorias e marcas vistas) | use depois de `get_audience_filter_catalog` com `section: "events"`; não invente categoria |
| `create_audience` | A | `name`, `source`, `filters` | não existe apagar, renomear nem editar audiência |

Armadilhas que valem para toda leitura com filtro: `value` de condition é **sempre string** (`"2"`, `"true"`); array interno de `filters` = grupo OU, itens do array externo = E; a relação `events` com janela de tempo é rejeitada em todas as formas; **no máximo 2 categorias RFM** por audiência (3 ou mais derrubam o backend). Detalhes em `audiencias.md`.

### CDP (objetos próprios)

| Capability | Tipo | O que importa | Armadilhas |
|---|---|---|---|
| `list_custom_objects` | Q | `items[]`: `objectApiName`, `objectLabel`, `ownership`, `status` | — |
| `get_custom_object_schema` | Q | `fields[]` (`fieldApiName`, `scalarFieldType`, `requiredStatus`, `enumOptions[]`), `relationships[]`, `uniqueConstraints[]` | — |
| `query_custom_object_records` | Q | `objectApiName`, `limit` (1 a 200), `cursor`, `sortField`/`sortDirection`, `filters[]` (`field`, `relationship`, `externalRecordId`; operadores `equals`, `contains`, `gte`, `lte`, `in`) → `items[]`, `totalRecords`, `nextCursor` | `totalRecords` conta sem paginar; a amostra traz dado pessoal: não reproduza na conversa |
| `list_custom_object_audience_sources` | Q | `sources[].id` (= `customObjectDefinitionId`), `fields[].fieldApiName` | só objetos ativos. Audiência pela CDP: `source: "custom_object"` com filtros `{ type: "field", apiName, operator, value }` (aqui `value` segue o tipo do campo). O objeto `standard_customer_object` tem `email_optin`, `whatsapp_optin`, `sms_optin`, `app_push_optin`, `rfm_category_label`, `ltv` |
| `get_custom_object_record` | Q | `objectApiName`, `externalRecordId` → `values`, `relationships` | o estado a preservar antes de `update` ou a confirmar antes de `delete` |
| `create_custom_object_record`, `update_custom_object_record`, `delete_custom_object_record` | A | `values`, `relationships`, `externalRecordId?` | `update` **substitui**: campo omitido é limpo; leia com `get_custom_object_record` e envie o estado completo |

O MCP não cria objeto, campo nem formulário: isso é na interface. Modelo de dados: `catalogo-e-cdp.md`.

### Bases de conhecimento (atendimento com IA)

| Capability | Tipo | O que importa | Armadilhas |
|---|---|---|---|
| `list_knowledge_bases`, `get_knowledge_base` | Q | `id`, `name`, `purpose`, `content`, `keywords`, `mainRules`, `exceptions`, `qualityHistory[]` (use a última: `score`, `aiScore`, `issues`, `suggestions`, `dimensionScores`, `fieldsMissing`) | sem paginação; corte `content` (200 a 400 caracteres) ou divida em duas chamadas |
| `get_knowledge_base_quality` | Q | `overallScore`, `pendingCount`, `bases[]` com `knowledgeBaseId` e `score` | vem **na raiz**, não em `quality`: leia `r.quality || r`. `pendingCount` já veio 0 com sugestões pendentes: conte a lista |
| `list_knowledge_base_suggestions` | Q | `name`, `reason` (por que a IA não respondeu), `knowledgeBaseId` | lista em `suggestions` ou `knowledgeBaseSuggestions`; `content` costuma ser esqueleto entre colchetes. É o sinal mais próximo de "conversa" que o MCP tem |
| `create_knowledge_base`, `update_knowledge_base`, `update_knowledge_base_suggestion_status`, `delete_knowledge_base` | A | — | `create` exige `businessId` no input; `update` exige `name` e `content` (reenvie tudo). Aprovar sugestão sem criar ou atualizar a base antes perde a sugestão. Fluxo em `bases-de-conhecimento.md` |

### Atendimento (caixa de entrada, casos e políticas)

Tudo exige a flag `AI_SUPPORT`. Leitura, métricas e QA em `atendimento.md`.

| Capability | Tipo | Input | O que importa | Armadilhas |
|---|---|---|---|---|
| `list_cases` | Q | `startDate`, `endDate` (ISO com hora), `dateField?` (`closedAt` padrão, `createdAt`, `supportReviewSentAt`), `attendanceType?` (`ai`, `hybrid`, `human`, `unknown`), `channel?`, `categoryId?`, `attendantId?`, `firstHumanResponseAt?` (`null`/`notNull`), `supportReviewRate?` (`notNull`), `page` (desde 1), `recordsPerPage` (até 100) | `cases[]` com os mesmos campos de `get_case`; `pagination.totalRecords` | **só casos encerrados**: aberto e backlog vêm de `list_threads`. `totalRecords` conta sem paginar |
| `get_case` | Q | `caseId` | `openedAt`, `closedAt`, `closureReason`, `resolutionTimeInMinutes`, `attendanceType`, `originChannel`, `firstCustomerMessageAt`, `firstHumanResponseAt`, `supportReviewSentAt`, `supportReviewRate`, `messageBreakdown` (humano, IA, sugestão da IA: quantidade e %), `moodSummary` (humor na primeira e na última mensagem, médio), `attendant`, `customer` (nome), `assignedCategories[]` | sem mensagens: leia `list_thread_messages` com `threadId`. `customer` é dado pessoal: nunca na conversa |
| `list_case_categories` | Q | — | `caseCategories[]`: `id`, `name`, `description`, `isDefault` | são os motivos que a plataforma atribui; mapeie para a taxonomia de `atendimento.md` |
| `list_threads` | Q | `page` (**desde 0**), `recordsPerPage` (até 100), `status?` (`active`, `waitingAttendant`, `waitingCustomer`, `ai`, `archived`), `channelTypes?`, `tagIds?`, `attendantId?` + `onlyAttendantThreads`, `isVisualized?`, `search?`, `sort?` | `threads[]` com cliente, canais, status, atendente, última mensagem, humor, etiquetas | `search` busca por nome ou identidade do cliente: use só para achar a conversa que o usuário citou |
| `list_thread_messages` | Q | `threadId`, `limit` (até 50), cursor (`occurredAt`, `createdAt`, `id` de `messages.nextCursor`), `direction?` | `messages.items[]` em ordem cronológica, com autor, direção, texto, anexos, status de entrega | um lote por chamada, do mais recente para trás; texto do cliente tem dado pessoal: mascare antes de citar |
| `list_thread_conversations`, `list_thread_participants` | Q | `threadId` | conversa por canal, identidade no canal, status; membros de grupo | — |
| `list_attendants` | Q | `includeInactive?` | `attendants[]`: `id`, nome, status de operação, nível de acesso | nome de atendente só na devolutiva interna |
| `get_policy_set` | Q | — | `policySet`: horário de atendimento, horário da IA, encerramento automático, fila, mensagens automáticas, canais com IA desativada | `null` = não configurado (diga; não é 24 h) |
| `is_in_business_hours` | Q | `timestamp?` | `isInBusinessHours` | uma chamada por instante: para classificar muitos casos, calcule pelo `policySet` |
| `has_open_thread` | Q | `identity` (telefone, email ou id do canal) | `hasOpenThread` | só para o cliente que o usuário trouxe; nunca em lote |
| `list_thread_tags`, `get_thread_tag` | Q | — / `threadTagId` | `threadTags[]` | filtram `list_threads` por `tagIds` |
| `list_message_presets` | Q | — | `messagePresets[]` (respostas prontas) | consulte antes de criar |
| `create_thread_tag` | A | `label`, `color` | `threadTag` | mesmo nome devolve a existente. Sem editar nem apagar |
| `create_message_preset` | A | `name`, `content` | `id` | não envia nada ao cliente. Sem editar nem apagar: confira o texto antes |

### Onsite (popups)

`list_onsite_popups` (Q, `page`, `recordsPerPage` até 50; `total`, `status`, `kind`, `publishedAt`), `get_onsite_popup` (Q), `get_onsite_popup_creation_catalog` (Q), `create_onsite_popup`, `update_onsite_popup`, `pause_onsite_popup` (A, só `id`), `publish_onsite_popup` (existe, mas a skill não usa: publicar é na interface). Nenhuma aceita `businessId` no input. O backend sanitiza HTML e remove URLs que não são https: confira com `get_onsite_popup`. `update` num popup publicado muda o rascunho, não o que está no ar: é preciso publicar de novo. Sem capability de métricas por popup (use `navigation_event_metrics` com eventos `popup_*`). Detalhes em `onsite.md`.

### Mídia paga e GA4

| Capability | Input | Saída | Armadilhas |
|---|---|---|---|
| `ga4_data` (R) | `dimensions: [{name}]`, `metrics: [{name}]`, `dateRanges: [{ startDate, endDate }]` (formato da Data API: `AAAA-MM-DD` ou `90daysAgo`), `limit`, `dimensionFilter?`, `orderBys?` | coluna `row_json` por linha; `date` como `AAAAMMDD` | `failed: No GA4 credentials found` sem integração. Métrica rejeitada: remova e registre |
| `meta_ads_data` (R) | `level` (account, campaign, adset, ad), `fields`, `timeRange { since, until }` **ou** `datePreset` (exclusivos), `timeIncrement` ("1" a "90", monthly, all_days), `breakdowns?`, `action_attribution_windows`, `limit` | `source_account_id`, `result_json` (linha da Insights API) | `No Meta Ads credentials found` sem integração. `actions`/`action_values` são listas `{ action_type, value }`: conte compra por **um** tipo só (`omni_purchase`, senão `purchase`) |
| `google_ads_data` (R) | `query` (GAQL), `pageSize?` | `result_json`, chaves camelCase ou snake_case | `cost_micros` ÷ 1.000.000 = reais. `No Google Ads credentials found` sem integração |

Pedidos-padrão que funcionam:

```js
// GA4 por canal e dia
{ dimensions: [{ name: "date" }, { name: "sessionDefaultChannelGroup" }], metrics: [{ name: "sessions" }, { name: "newUsers" }, { name: "transactions" }, { name: "totalRevenue" }], dateRanges: [{ startDate: "2026-08-01", endDate: "2026-09-30" }], limit: 100000 }
// funil: metrics sessions, itemViewEvents, addToCarts, checkouts, ecommercePurchases, totalRevenue
// mídia fora do Meta/Google: dims date, sessionSourceMedium, sessionCampaignName + advertiserAdCost, advertiserAdClicks (se rejeitar, repita sem essas duas)
// SEO: dimensionFilter { filter: { fieldName: "sessionDefaultChannelGroup", stringFilter: { matchType: "EXACT", value: "Organic Search" } } } com dim landingPagePlusQueryString
// Meta
{ level: "campaign", fields: ["campaign_id","campaign_name","objective","spend","impressions","clicks","inline_link_clicks","actions","action_values","purchase_roas"], timeRange: { since: "2026-08-01", until: "2026-09-30" }, timeIncrement: "1", action_attribution_windows: ["7d_click","1d_view"], limit: 100000 }
// Google
{ query: "SELECT segments.date, campaign.id, campaign.name, campaign.status, campaign.advertising_channel_type, metrics.cost_micros, metrics.impressions, metrics.clicks, metrics.conversions, metrics.conversions_value FROM campaign WHERE segments.date BETWEEN '2026-08-01' AND '2026-09-30' AND metrics.impressions > 0" }
```

| Capability | Tipo | Saída | Para quê |
|---|---|---|---|
| `list_meta_ad_account_summaries`, `list_google_ad_account_summaries` | Q | `metaAdAccounts[]` / `googleAdAccounts[]`: `id`, `name`, `externalId` | lista vazia = sem integração: não dispare `meta_ads_data` ou `google_ads_data` à toa |
| `list_meta_custom_audiences` | Q | `adAccounts[]`: `id`, `name`, `syncStatus`, `audiences[]` com `activeCampaigns[]` | quais públicos a Adstart alimenta na Meta e se a sincronização está de pé |
| `list_google_customer_match_audiences` | Q | `googleCustomers[]` com o mesmo formato | idem no Google |
| `get_business_profile` | Q | `business`: `name`, `status`, `websiteUrl`, `sectorLabel`/`sectorKey`, `subSectorLabel`/`subSectorKey`, `tags[]` | setor e subsetor (o mesmo setor do `benchmark_snapshots`) |

Receita do GA4 é a que a tag viu: diferença de 5 a 15% para os pedidos é normal; acima disso, a tag perde compras (achado de medição). Fallbacks quando a integração falta (GA4 por origem/mídia, SDK por `utm_source`) e como dizê-los: `analises.md`.

### O que não existe no MCP

Metas (da loja, canal ou CRM), Search Console (só o benchmark de CTR), TikTok/Pinterest/outras mídias, velocidade de página, custo e margem de produto, motivo de recusa de pagamento, GA4 conectado ou não (só a exportação revela), status da transportadora e código de rastreio, conversas de helpdesk fora da Adstart, opt-in pronto fora da CDP, reputação de domínio de email, configuração do número de WhatsApp, cupons, links curtos. Peça ao usuário ou use premissa declarada. Antes de afirmar que algo não existe, rode `search`.

## 3. Disparar exportações e checar

Bloco de disparo (até ~10 por `execute`; repita o padrão em blocos seguintes):

```js
const END = new Date().toISOString(), START = new Date(Date.now() - 730 * 86400000).toISOString(), START90 = new Date(Date.now() - 90 * 86400000).toISOString();
const out = {};
const exp = async (k, capabilityId, input) => { try { const r = await tools.call_tool({ capabilityId, input }); out[k] = r.requestId || { status: r.status }; } catch (e) { out[k] = { error: String(e.message || e).slice(0, 200) }; } };
await exp("orders", "ecommerce_orders", { startDate: START, endDate: END });
await exp("items", "ecommerce_order_products", { startDate: START, endDate: END });
await exp("customers", "customers", {});
await exp("nav_summary", "navigation_event_metrics", { startDate: START90, endDate: END, groupBy: "summary" });
await exp("campaigns", "message_campaign_metrics", { startDate: START90, endDate: END, groupBy: "campaign" });
return out;   // guarde os requestId: são a única chave para checar
```

Polling num laço dentro do mesmo `execute` (sem sleep: cada rodada é uma ida ao backend; o teto evita estourar o tempo):

```js
const ids = { orders: "REQ_1", items: "REQ_2", customers: "REQ_3" };   // cole os requestId
const done = {}; let rounds = 0;
while (Object.keys(done).length < Object.keys(ids).length && rounds < 25) {
  rounds++;
  for (const [k, requestId] of Object.entries(ids)) {
    if (done[k]) continue;
    try {
      const r = await tools.call_tool({ capabilityId: "check_resource", input: { requestId } });
      if (r.status === "completed" || r.status === "failed") done[k] = { status: r.status, url: r.downloadUrl || null, expiresAt: r.expiresAt || null, error: r.errorMessage || null };
    } catch (e) { done[k] = { status: "error", error: String(e.message || e).slice(0, 200) }; }
  }
}
const pending = Object.keys(ids).filter(k => !done[k]);
return { rounds, done, pending };   // pending não vazio: rode este bloco de novo só com eles
```

- Pedidos de 24 meses numa loja grande podem ficar `queued` mais de 10 minutos. Depois de alguns ciclos, dispare também uma exportação estreita (só o período analisado) e use a que chegar; prefira a longa se completar.
- `failed` com "No ... credentials found" = integração não conectada: registre e siga com o fallback.
- Erro na própria chamada de disparo (data sem `Z`, campo inválido): corrija e dispare só aquela.
- `metadata.rowCount` costuma vir vazio: conte as linhas depois de ler.
- `status: "completed"` indica que a consulta terminou, não que tem linhas: arquivo só com cabeçalho é período sem dado.

## 4. Os três modos de dados brutos

O CSV inteiro nunca volta para a conversa, mas dá para lê-lo dentro do `execute`. Escolha o modo nesta ordem e **diga no começo da entrega em que modo a análise foi feita e o que ficou de fora**.

**Modo 1: dados completos, lidos por você.** Duas vias, sem o usuário baixar nada:

- **1a. No `execute`, com `tools.fetch_url` (padrão, funciona em qualquer plataforma).** Leia a exportação concluída em blocos, agregue em JavaScript e devolva só números. Medido: 2,7 MB (8.400 linhas de itens de pedido) em ~4 s, em dois blocos. Limite de 20 MB por arquivo; acima disso, ou se o `execute` estourar o tempo, exporte um período menor (por trimestre) e some.
- **1b. No sandbox, com Python.** Quando a conversa tem execução de código com rede liberada e a conta pede pandas (coortes, afinidade, `merge_asof` de atribuição, gráfico). O link vale 10 minutos: chame `check_resource` logo antes de baixar. Download bloqueado: volte à 1a.

Leitor para a via 1a (cole no começo do `execute`; o `requestId` vem do bloco de disparo da seção 3):

```js
const parse = l => { const o = []; let cur = "", q = false;
  for (let i = 0; i < l.length; i++) { const ch = l[i];
    if (q) { if (ch === '"') { if (l[i + 1] === '"') { cur += '"'; i++; } else q = false; } else cur += ch; }
    else if (ch === '"') q = true; else if (ch === ",") { o.push(cur); cur = ""; } else cur += ch; }
  o.push(cur); return o; };
async function eachRow(requestId, onRow) {
  const s = await tools.call_tool({ capabilityId: "check_resource", input: { requestId } });
  if (s.status !== "completed" || !s.downloadUrl) return { status: s.status, error: s.errorMessage || null };
  let off = 0, carry = "", head = null, rows = 0, bad = 0, bytes = null;
  for (let k = 0; k < 20; k++) {
    const f = await tools.fetch_url({ url: s.downloadUrl, offsetBytes: off }); bytes = f.totalBytes;
    const parts = (carry + f.body).split("\n"); carry = f.eof ? "" : parts.pop();
    for (const line of parts) { if (!line) continue; const c = parse(line.replace(/\r$/, ""));
      if (!head) { head = c; continue; }
      if (c.length !== head.length) { bad++; continue; }
      const r = {}; head.forEach((h, i) => { r[h] = c[i] === "\\N" || c[i] === "" ? null : c[i]; }); onRow(r); rows++; }
    if (f.eof) break; off = f.nextOffsetBytes;
  }
  return { status: "ok", rows, bad, bytes };
}
const brMes = t => new Date(new Date(String(t).replace(" ", "T") + (/[zZ]|[+-]\d\d:?\d\d$/.test(t) ? "" : "Z")).getTime() - 3 * 3600000).toISOString().slice(0, 7);
// exemplo: receita e pedidos aprovados por mês (Brasília)
const ok = new Set(["PAYMENT_APPROVED", "INVOICED", "DELIVERED"]), mes = {};
const info = await eachRow("REQ_PEDIDOS", r => { if (!ok.has(r.status)) return;
  const m = (mes[brMes(r.order_time)] ||= { pedidos: 0, receita: 0 }); m.pedidos++; m.receita += Number(r.order_total_value) || 0; });
return { info, mes };
```

Regras da via 1a:

- **Agregue dentro do `execute`.** Nunca devolva linha com email, telefone, nome ou endereço. Cliente se identifica por `user_email` minúsculo e sem espaços, usado só como chave dentro do código.
- **Um arquivo grande por `execute`.** Pedidos e itens de 24 meses em chamadas separadas; o resultado de uma (ex.: primeira compra por email) volta como agregado e entra na próxima como parâmetro só se for pequeno; senão, refaça a leitura.
- `bad` maior que 0 = linhas com quebra de linha dentro de um campo: diga quantas ficaram de fora. `rows: 0` com `status: "ok"` = período sem dado.
- Os cálculos de `analises.md` estão escritos em pandas; na via 1a, reproduza a mesma regra em JavaScript (mesmos filtros de status, fuso de Brasília, mesma janela) e diga que é a mesma regra.

**Modo 2: o usuário baixa e anexa.** Só quando o Modo 1 não serve (arquivo acima de 20 MB que não dá para fatiar, `fetch_url` com erro). Gere os links com `check_resource` **na hora de mostrar** (valem 10 minutos), um por arquivo, com o nome sugerido (`pedidos.csv`, `itens.csv`...), e peça que ele baixe e arraste aqui. Avise: o link dá acesso a dados de clientes e não deve ser repassado; se vencer, peça e você gera outro. Analise no sandbox. Se ele não puder, caia no Modo 3.

**Modo 3: leve.** Só consultas que respondem na hora: contagens por filtro (`preview_audience_customers`), RFM com faixas (`get_latest_rfm_analysis`), resultado do WhatsApp com receita atribuída pela Adstart (`get_business_message_insights`), mais vendidos por receita e unidades (`list_product_recommendation_sales_performance`), alcance por etapa de jornada (`get_message_campaign_flow_node_impact`), casos de atendimento (`list_cases`), `list_*` (campanhas, audiências, templates, bases, popups, feeds), estoque, feed, grafos, bases e sugestões, `query_custom_object_records` (`totalRecords`). Dá para dimensionar segmentos, ver o que vende, medir o WhatsApp e o atendimento, inventariar a conta. Não dá para: receita total e ticket calculados, recompra, coortes, sazonalidade, afinidades, métricas de email por campanha, mídia e GA4. Diga isso com essas palavras.

### Python mínimo (Modos 1b e 2)

```python
import io, json, urllib.request
import pandas as pd

def baixar(url):                                   # Modo 1b (o link vale 10 min)
    req = urllib.request.Request(url, headers={"User-Agent": "adstart-skill"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return io.BytesIO(r.read())                 # HTTP 403 = URL expirada: check_resource de novo

def ler(fonte):                                    # URL baixada (Modo 1b) ou caminho do anexo (Modo 2)
    df = pd.read_csv(fonte, na_values=["\\N"], keep_default_na=True, low_memory=False,
                     dtype={"user_phone": str, "phone": str, "zip_code": str, "order_id": str})
    for c in ["order_time", "created_at", "event_time", "full_timestamp", "first_event_at", "last_event_at"]:
        if c in df:                                  # tudo UTC; full_timestamp vem sem Z: UTC por premissa
            df[c] = pd.to_datetime(df[c], utc=True, errors="coerce").dt.tz_convert("America/Sao_Paulo")
    return df

def expandir_json(df, col):                        # ga4_data -> row_json; meta/google -> result_json
    return pd.json_normalize(df[col].dropna().map(json.loads))

pedidos = ler(baixar(URL_PEDIDOS))
aprovados = pedidos[pedidos["status"].isin(["PAYMENT_APPROVED", "INVOICED", "DELIVERED"])]
print(len(pedidos), "linhas;", aprovados["order_total_value"].sum())
```

Cuidados de leitura:

- Nulos vêm como `\N`. Telefone, CEP e ids como texto (zeros à esquerda).
- Datas em UTC: converta para Brasília antes de agrupar por dia, dia da semana ou hora. `date` do GA4 é `AAAAMMDD` (`pd.to_datetime(x, format="%Y%m%d")`). Métricas de campanha por dia usam `account_timezone_year/month/day`.
- Taxas de `message_campaign_metrics` são frações.
- `customers.addresses` é JSON em texto. Cliente se identifica por `user_email` (ou telefone quando não há email).
- No GA4, o `row_json` pode vir com nomes ou em ordem: guarde a ordem de `dimensions` e `metrics` pedida para cada exportação.
- Google Ads: chave `costMicros` ou `cost_micros`. Meta: `actions` como lista.
- Não mostre linhas com email, telefone ou nome na conversa: entregue agregados. Arquivo de saída para baixar, se houver, sem dado pessoal.

## 5. Actions: regras de segurança

- **Só com pedido explícito do usuário** ("cria", "monta", "pode subir") e confirmação do que será criado (nome, conteúdo, audiência, canal) antes do `execute`. Análise, diagnóstico e plano nunca disparam action.
- **Tudo nasce como rascunho**: campanha `in-edition`, email `draft`, popup em draft, WhatsApp `pending` até a Meta aprovar. **Nada vai ao ar pela skill**: nunca chame `update_message_campaign` com `status: "active"` nem `publish_onsite_popup`, mesmo com pedido do usuário; ativar campanha e publicar popup e email é na interface, por ele. Pausar só com pedido explícito.
- **Antes de criar, procure o que já existe** (`list_*` com o nome): reaproveite template aprovado, audiência equivalente, campanha parecida. Nome de template WhatsApp é único no business e cada criação entra na fila da Meta.
- **Depois de criar, leia de volta** (`get_*`, grafo, `get_audience`) e mostre ao usuário o id e o estado real. Em erro no meio de uma sequência, não repita o que já foi criado: leia o estado e continue do último passo bom.
- **Não há desfazer para quase nada**: não existe apagar audiência, template de email, WhatsApp, SMS, web push ou app push, etiqueta de conversa nem resposta pronta. Pense antes de criar; testes poluem a conta do cliente.
- **Excluir** (`delete_knowledge_base`, `delete_custom_object_record`, `delete_message_campaign_flow_node_branch`) só com pedido explícito, dizendo o que será removido e que não volta. Prefira encerrar por atualização quando der.
- **`update` que substitui** (registro da CDP, base de conhecimento, template de app push, template de email pelo builder): leia o estado atual (`get_custom_object_record`, `get_knowledge_base`, `get_app_push_template`, `get_email_template`) e reenvie completo, senão campos somem.
- **Actions do atendimento** (`create_thread_tag`, `create_message_preset`) não falam com cliente nenhum, mas ficam para toda a equipe e não se apagam pelo MCP: mesma regra de pedido e confirmação, com a lista final de nomes e textos à vista.
- Campos que existem na leitura mas não na criação (`entryMode`, cooldown, `utmConfig` de campanha) se configuram na interface: diga isso em vez de tentar.
- Feche toda produção com a linha do que está no ar: "nada disto chegou ao cliente final" enquanto houver só rascunhos.
