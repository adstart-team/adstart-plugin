# Extração pelo MCP para o review

Verificado em 16 out 2026 numa conta de teste com `get_schema` full e exportações reais. Tudo via `execute` do MCP da Adstart; projete o `return`. Quirks gerais em `../../../shared/mcp-fontes.md`.

## Sumário

1. Primeira chamada: inventário, grafos e disparo das exportações
2. Segunda chamada: `check_resource` e download
3. Colunas reais dos CSVs
4. Arquivos que a análise espera

## 1. Primeira chamada

```js
const now = new Date();
const END = now.toISOString();
const START = new Date(now.getTime() - 30 * 86400000).toISOString();          // período do review
const ATTR_DAYS = 7;                                                           // janela de atribuição (brief pode mudar)
const ORDERS_END = new Date(now.getTime() + 0).toISOString();
const out = { listedAt: END, period: { START, END }, campaigns: [], graphs: {}, exports: {} };
const exp = async (k, capabilityId, input) => { try { const r = await tools.call_tool({ capabilityId, input }); out.exports[k] = { requestId: r.requestId, status: r.status }; } catch (e) { out.exports[k] = { error: String(e.message || e) }; } };

// inventário: statuses sempre explícitos (sem eles o total variou 106 → 3 no mesmo dia)
const lc = await tools.call_tool({ capabilityId: "list_message_campaigns", input: { statuses: ["active", "paused", "in-edition"] } });
out.campaigns = (lc.messageCampaigns || []).map(c => ({ id: c.id, name: c.name, status: c.status, trigger: c.trigger, scheduling: c.scheduling, audienceId: c.audienceId || null, firstSentAt: c.firstSentAt, createdAt: c.createdAt, utm: c.utmConfig || null }));

// grafo das campanhas em análise (templates por nó, nós A/B, bloqueios); limite a 15 por chamada
const TARGET_IDS = out.campaigns.filter(c => c.status !== "in-edition").slice(0, 15).map(c => c.id);
for (const id of TARGET_IDS) {
  try {
    const g = await tools.call_tool({ capabilityId: "get_message_campaign_graph", input: { messageCampaignId: id } });
    out.graphs[id] = { nodes: (g.flowNodes || []).map(n => ({ id: n.id, emailTemplateId: n.emailTemplateId || null, whatsappTemplateId: n.whatsappTemplateId || null, smsTemplateId: n.smsTemplateId || null, filter: n.booleanDecisionFilter || null, abVariants: n.abTestVariantsCount || null, secondsToWait: n.secondsToWait || null, utm: n.utmConfig || null, errors: n.recentExecutionErrorGroups || null })), edges: (g.edges || []).map(e => ({ from: e.fromNodeId || e.sourceNodeId, to: e.toNodeId || e.targetNodeId, options: e.options || e.edgeOptions || null })), blockers: g.publicationBlockers || null };
  } catch (e) { out.graphs[id] = { error: String(e.message || e) }; }
}

// exportações (CSV assíncrono)
await exp("metrics_campaign", "message_campaign_metrics", { startDate: START, endDate: END, groupBy: "campaign" });
await exp("metrics_day", "message_campaign_metrics", { startDate: START, endDate: END, groupBy: "campaign_day", limit: 10000 });
await exp("metrics_event_type", "message_campaign_metrics", { startDate: START, endDate: END, groupBy: "campaign_event_type", limit: 10000 });
await exp("events", "message_campaign_events", { startDate: START, endDate: END, limit: 500000 });
await exp("orders", "ecommerce_orders", { startDate: START, endDate: new Date(now.getTime() + ATTR_DAYS * 86400000).toISOString(), status: "PAYMENT_APPROVED" });
await exp("benchmark", "benchmark_snapshots", { startDate: new Date(now.getTime() - 365 * 86400000).toISOString(), endDate: END });
return out;
```

Os campos de nó e aresta acima (`emailTemplateId`, `booleanDecisionFilter`, `utmConfig`, `recentExecutionErrorGroups`) foram vistos em grafos reais; `whatsappTemplateId`, `smsTemplateId`, `abTestVariantsCount`, `secondsToWait` são os nomes de `nodeOptions` em `add_message_campaign_flow_node` e **não foram confirmados** como campos de leitura do nó (a conta só tinha nós de email). Se vierem `null` em todos, inspecione `Object.keys` de um nó e ajuste.

Para uma única campanha, acrescente `messageCampaignId` nas três `message_campaign_metrics` e em `message_campaign_events`.

## 2. Segunda chamada e download

```js
const ids = { metrics_campaign: "...", metrics_day: "...", metrics_event_type: "...", events: "...", orders: "...", benchmark: "..." };
const out = {};
for (const [k, requestId] of Object.entries(ids)) {
  const r = await tools.call_tool({ capabilityId: "check_resource", input: { requestId } });
  out[k] = { status: r.status, url: r.downloadUrl || null, error: r.errorMessage || null, rows: r.metadata && r.metadata.rowCount || null, expired: r.expired || false };
}
return out;
```

Repita até nenhum `queued`/`processing`. Depois, em até 10 minutos:

Salve cada `downloadUrl` em `adstart-crm-workspace/<slug>/review-<periodo>/<nome>.csv`, com os nomes `metrics_campaign`, `metrics_day`, `metrics_event_type`, `events`, `orders` e `benchmark`, todos dentro dos 10 minutos.

URL expirada: `check_resource` de novo no mesmo `requestId` devolve outra.

## 3. Colunas reais dos CSVs

Nulos vêm como `\N`. Datas serializadas como `YYYY-MM-DD HH:MM:SS` (sem fuso; trate como UTC).

**`message_campaign_metrics`** (os três `groupBy`, mesmas colunas): `message_campaign_id`, `account_timezone_day`, `account_timezone_month`, `account_timezone_year` (preenchidos só em `campaign_day`), `event_type` (preenchido só em `campaign_event_type`: `email-sent`, `email-delivered`, `email-opened`, `email-clicked`, e os demais `email-*` quando ocorrem), `events_count`, `sent_messages`, `delivered_messages`, `opened_messages`, `clicked_messages`, `bounced_messages`, `complained_messages`, `unsubscribed_messages`, `delivery_rate`, `open_rate`, `click_rate`, `bounce_rate`, `complaint_rate`, `unsubscribe_rate` (frações 0 a 1), `first_event_at`, `last_event_at`. Em `campaign_event_type`, cada linha tem só o contador do próprio evento (`email-opened` → `opened_messages`), e as taxas vêm 0: use a linha de `campaign` para as taxas.

**`message_campaign_events`**: `id`, `type` (`email-sent`, `email-delivered`, `email-opened`, `email-clicked`, `email-bounced`, `email-complained`, `email-unsubscribed`, `email-subscribed`; e também `whatsapp-sent`, `whatsapp-delivered`, `whatsapp-read`, `whatsapp-reacted`, não listados no schema), `business_id`, `external_message_id`, `external_event_id`, `full_timestamp`, `account_timezone_day/month/year`, `email_sent_message_id`, `email_message_template_id` (a chave para separar variantes A/B), `email_domain`, `customer_email`, `bounce_type`, `bounce_sub_type`, `click_link`, `complaint_type`, `origin` (`aws` = email, `meta` = WhatsApp), `message_campaign_id` (vazio em envios de teste e WhatsApp), `batch_messaging_id`, `created_at`. O filtro `eventType` do input aceita só os `email-*`.

**`ecommerce_orders`** (ver `shared/mcp-fontes.md`): `order_id`, `order_time`, `status`, `order_total_value`, `order_shipping_value`, `user_email`, `user_phone`, `payment_method_name`, `order_origin`, `marketplace_name`, `city`, `address_state`.

**`benchmark_snapshots`**: `metric_key`, `dimension_type` (só `sector` visto), `dimension_value` (ex.: `informatica`), `snapshots_count`, `min_value_min`, `max_value_max`, `average_value_mean`, `p50_value_mean`, `p75_value_mean`, `p90_value_mean`, `range_start_date`, `range_end_date`. `metric_key` vistos: `ADSTART_ECOM_AOV`, `ADSTART_ECOM_GLOBAL_ROAS`, `ADSTART_ECOM_MEDIA_PERCENTAGE`, `CAC_NEW_CUSTOMERS`, `CAC_TOTAL_CUSTOMERS`, `FACEBOOK_COST_PER_ACTION_ADD_TO_CART`, `FACEBOOK_COST_PER_ACTION_INITIATE_CHECKOUT`, `FACEBOOK_COST_PER_ACTION_PURCHASE`, `FACEBOOK_CPC`, `FACEBOOK_CPM`, `FACEBOOK_CTR`, `FACEBOOK_ROAS`, `GOOGLE_ANALYTICS_AVERAGE_PURCHASE_REVENUE`, `GOOGLE_ANALYTICS_AVERAGE_SESSION_DURATION`, `GOOGLE_ANALYTICS_SESSION_CONVERSION_RATE`, `GOOGLE_CONVERSIONS_VALUE_BY_COST`, `GOOGLE_COST_PER_ADD_TO_CART`, `GOOGLE_COST_PER_PURCHASE`, `GOOGLE_CPC`, `GOOGLE_CPM`, `GOOGLE_CTR`, `GOOGLE_SEARCH_CONSOLE_CTR`. **Nenhuma de email.**

## 4. Arquivos

Na pasta `review-<periodo>/`: os seis CSVs acima, `campaigns.json` (o `out.campaigns` e `out.graphs` da primeira chamada, com `listedAt`) e `metas.json` (`{ "<campaignId>": { "open_rate": 0.25, "click_rate": 0.03, "orders": 40, "revenue": 12000, "ab_metric": "click_rate" } }`, copiado do brief/estratégia). A análise (`analise.md`, seção 5) lê exatamente isso.
