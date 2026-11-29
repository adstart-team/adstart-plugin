# Extração pelo MCP: as duas chamadas, o download e o contrato de arquivos

Tudo passa por `execute` do MCP da Adstart (Code Mode). Projete o `return` sempre: só `requestId`/`status` das exportações e resumos das queries. Datas de resource em UTC com `Z` (Brasília = UTC−3: o dia local `2026-09-01` começa em `2026-09-01T03:00:00.000Z` e termina em `2026-09-02T02:59:59.999Z`).

## 0. Períodos

Defina antes de chamar: `A` (analisado), `B` (comparação, mesmo número de dias, imediatamente anterior) e `YOY` (mesmo período do ano anterior, só com 13 meses ou mais de pedidos). A exportação de pedidos começa **12 meses antes** do início mais antigo (B ou YoY) para que "cliente novo" signifique "sem pedido pago no último ano", e termina no fim de A. Mídia, GA4 e métricas de campanha cobrem de B a A com granularidade diária (o script separa os períodos pela data). Navegação não agrupa por dia: uma exportação por período, com sufixo `_A` e `_B`.

## 1. Disparar as exportações: três chamadas, uma de cada vez

Uma única chamada de `execute` com todas as exportações (~30 `call_tool`) **estoura o tempo do MCP**, e quatro chamadas disparadas em paralelo derrubaram o backend da Adstart por 10 minutos (22 out 2026). Por isso: **três chamadas, em sequência**, cada uma com seu bloco. Guarde os `requestId` de cada retorno; no fim monte o `manifest.json` (seção 1.4).

Defina as datas uma vez e cole o mesmo cabeçalho nos três blocos:

```js
// cabeçalho comum (cole no início de cada bloco)
const A = ["2026-09-01", "2026-09-30"], B = ["2026-08-01", "2026-08-31"], YOY = ["2025-09-01", "2025-09-30"]; // YOY = null se não houver 13 meses
const z0 = ymd => `${ymd}T03:00:00.000Z`;
const z1 = ymd => { const d = new Date(`${ymd}T00:00:00Z`); d.setUTCDate(d.getUTCDate() + 1); return `${d.toISOString().slice(0, 10)}T02:59:59.999Z`; };
const minusMonths = (ymd, n) => { const d = new Date(`${ymd}T00:00:00Z`); d.setUTCMonth(d.getUTCMonth() - n); return d.toISOString().slice(0, 10); };
const earliest = YOY ? (YOY[0] < B[0] ? YOY[0] : B[0]) : B[0];
const out = { exports: {}, queries: {} };
const exp = async (name, capabilityId, input) => { try { const r = await tools.call_tool({ capabilityId, input }); out.exports[name] = { requestId: r.requestId, status: r.status }; } catch (e) { out.exports[name] = { error: String(e.message || e) }; } };
const ga4 = async (name, dimensions, metrics, dateRanges, extra = {}) => exp(name, "ga4_data", { dimensions: dimensions.map(n => ({ name: n })), metrics: metrics.map(n => ({ name: n })), dateRanges, limit: 100000, ...extra });
const q = async (name, capabilityId, input, project) => { try { const r = await tools.call_tool({ capabilityId, input }); out.queries[name] = project(r); } catch (e) { out.queries[name] = { error: String(e.message || e) }; } };
```

### 1.1 Bloco 1: pedidos, itens e GA4

```js
// Pedidos de 12 meses antes do início mais antigo (para "cliente novo" = sem pedido pago no último ano) até o fim de A, todos os status.
await exp("orders", "ecommerce_orders", { startDate: z0(minusMonths(earliest, 12)), endDate: z1(A[1]) });
await exp("order_items", "ecommerce_order_products", { startDate: z0(earliest), endDate: z1(A[1]) });
await ga4("ga4_channels", ["date", "sessionDefaultChannelGroup"], ["sessions", "newUsers", "transactions", "totalRevenue"], [{ startDate: B[0], endDate: A[1] }]);
await ga4("ga4_funnel", ["date"], ["sessions", "itemViewEvents", "addToCarts", "checkouts", "ecommercePurchases", "totalRevenue"], [{ startDate: B[0], endDate: A[1] }]);
await ga4("ga4_devices", ["date", "deviceCategory"], ["sessions", "transactions", "totalRevenue"], [{ startDate: B[0], endDate: A[1] }]);
// fallback de mídia (Google Ads, Meta, TikTok, Pinterest...): origem/mídia e campanha por dia; custo e cliques só quando o GA4 está vinculado à conta de anúncios
await ga4("ga4_sources", ["date", "sessionSourceMedium", "sessionCampaignName"], ["sessions", "transactions", "totalRevenue", "advertiserAdCost", "advertiserAdClicks"], [{ startDate: B[0], endDate: A[1] }]);
const organic = { dimensionFilter: { filter: { fieldName: "sessionDefaultChannelGroup", stringFilter: { matchType: "EXACT", value: "Organic Search" } } }, orderBys: [{ metric: { metricName: "sessions" }, desc: true }], limit: 200 };
await ga4("ga4_landing_organic_A", ["landingPagePlusQueryString"], ["sessions", "transactions", "totalRevenue"], [{ startDate: A[0], endDate: A[1] }], organic);
await ga4("ga4_landing_organic_B", ["landingPagePlusQueryString"], ["sessions", "transactions", "totalRevenue"], [{ startDate: B[0], endDate: B[1] }], organic);
if (YOY) await ga4("ga4_channels_yoy", ["date", "sessionDefaultChannelGroup"], ["sessions", "newUsers", "transactions", "totalRevenue"], [{ startDate: YOY[0], endDate: YOY[1] }]);
return out;
```

**`ga4_sources` rejeitado** (propriedade sem vínculo com o Google Ads, ou métrica desconhecida): repita só essa exportação com `["sessions", "transactions", "totalRevenue"]` e registre no manifest; o fallback de mídia segue sem custo.

**Pedidos pesados**: em lojas grandes a exportação de pedidos de 25 meses pode ficar `queued` por muitos minutos. Se depois de 5 minutos ela ainda não estiver `completed`, dispare **também** uma exportação estreita (`startDate: z0(B[0])`, mesmo `endDate`) com o nome `orders` e use-a para fechar o review; o script avisa que, com histórico curto, "cliente novo" é aproximado. Não cancele a longa: se completar a tempo, prefira-a.

### 1.2 Bloco 2: mídia paga e navegação

```js
await exp("meta_ads", "meta_ads_data", { level: "campaign", fields: ["campaign_id", "campaign_name", "objective", "spend", "impressions", "clicks", "inline_link_clicks", "actions", "action_values", "purchase_roas"], timeRange: { since: B[0], until: A[1] }, timeIncrement: "1", action_attribution_windows: ["7d_click", "1d_view"], limit: 100000 });
await exp("google_ads", "google_ads_data", { query: `SELECT segments.date, campaign.id, campaign.name, campaign.status, campaign.advertising_channel_type, metrics.cost_micros, metrics.impressions, metrics.clicks, metrics.conversions, metrics.conversions_value FROM campaign WHERE segments.date BETWEEN '${B[0]}' AND '${A[1]}' AND metrics.impressions > 0` });
for (const [tag, P] of [["A", A], ["B", B]]) {
  for (const g of ["summary", "event_type", "utm_source", "url"]) {
    await exp(`nav_${g}_${tag}`, "navigation_event_metrics", { startDate: z0(P[0]), endDate: z1(P[1]), groupBy: g, limit: g === "url" ? 300 : 1000 });
  }
}
return out;
```

### 1.3 Bloco 3: CRM, benchmark, feed e queries leves

```js
await exp("campaign_metrics_day", "message_campaign_metrics", { startDate: z0(B[0]), endDate: z1(A[1]), groupBy: "campaign_day" });
await exp("benchmark", "benchmark_snapshots", { startDate: z0(minusMonths(A[1], 12)), endDate: z1(A[1]) });
await exp("feed", "product_feed_items", {});
await q("campaigns", "list_message_campaigns", { statuses: ["active", "paused", "in-edition"] }, r => (r.messageCampaigns || []).map(c => ({ id: c.id, name: c.name, status: c.status, trigger: c.trigger, scheduling: c.scheduling, audienceId: c.audienceId, firstSentAt: c.firstSentAt })));
await q("kb_suggestions", "list_knowledge_base_suggestions", {}, r => (r.suggestions || r.knowledgeBaseSuggestions || []).slice(0, 100).map(s => ({ name: s.name, reason: (s.reason || "").slice(0, 300), knowledgeBaseId: s.knowledgeBaseId || null })));
const inv = []; let page = 1, total = 0;
do { const r = await tools.call_tool({ capabilityId: "list_product_inventory", input: { page, recordsPerPage: 50 } }); total = r.pagination.total; inv.push(...r.items.map(i => ({ sku: i.platformSkuId, product: i.platformProductId, name: i.productName, variant: i.skuName, status: i.skuStatus, qty: i.availableQuantity, updatedAt: i.inventoryUpdatedAt }))); page++; } while (inv.length < total && page <= 40);
out.queries.inventory = { total, items: inv };
return out;
```

Grave na pasta `data/`: `campaigns.json` (array), `inventory.json` (`{ total, items }`), `kb_suggestions.json` (array). Acima de 2.000 SKUs, pagine o estoque em chamadas separadas por faixa de `page`. Campanhas que já enviaram podem aparecer só com `statuses: ["deleted"]`, mas em 22 out 2026 esse valor foi rejeitado numa conta: se precisar nomear uma campanha com métrica e sem nome, tente uma chamada à parte e aceite o id se falhar.

### 1.4 `manifest.json`

Monte à mão com os `requestId` dos três blocos (o bloco `ga4` abaixo é fixo e descreve a ordem das colunas pedidas; copie como está):

```json
{
  "periods": { "A": ["2026-09-01", "2026-09-30"], "B": ["2026-08-01", "2026-08-31"], "YoY": ["2025-09-01", "2025-09-30"] },
  "ga4": {
    "ga4_channels": { "dimensions": ["date", "sessionDefaultChannelGroup"], "metrics": ["sessions", "newUsers", "transactions", "totalRevenue"] },
    "ga4_channels_yoy": { "dimensions": ["date", "sessionDefaultChannelGroup"], "metrics": ["sessions", "newUsers", "transactions", "totalRevenue"] },
    "ga4_funnel": { "dimensions": ["date"], "metrics": ["sessions", "itemViewEvents", "addToCarts", "checkouts", "ecommercePurchases", "totalRevenue"] },
    "ga4_devices": { "dimensions": ["date", "deviceCategory"], "metrics": ["sessions", "transactions", "totalRevenue"] },
    "ga4_landing_organic_A": { "dimensions": ["landingPagePlusQueryString"], "metrics": ["sessions", "transactions", "totalRevenue"] },
    "ga4_landing_organic_B": { "dimensions": ["landingPagePlusQueryString"], "metrics": ["sessions", "transactions", "totalRevenue"] },
    "ga4_sources": { "dimensions": ["date", "sessionSourceMedium", "sessionCampaignName"], "metrics": ["sessions", "transactions", "totalRevenue", "advertiserAdCost", "advertiserAdClicks"] }
  },
  "requestIds": { "orders": "...", "order_items": "...", "ga4_channels": "...", "meta_ads": "...", "google_ads": "...", "nav_summary_A": "...", "campaign_metrics_day": "...", "benchmark": "...", "feed": "..." },
  "sector": null,
  "listed_at": "2026-10-22T14:00:00.000Z"
}
```

Se alguma exportação voltar `error` na própria chamada (data sem `Z`, campo inválido), corrija e dispare **só ela** de novo, numa chamada curta.

## 2. Checar e baixar

```js
const ids = { orders: "...", order_items: "...", ga4_channels: "...", ga4_funnel: "...", ga4_devices: "...", ga4_landing_organic_A: "...", ga4_landing_organic_B: "...", ga4_sources: "...", ga4_channels_yoy: "...", meta_ads: "...", google_ads: "...", nav_summary_A: "...", nav_event_type_A: "...", nav_utm_source_A: "...", nav_url_A: "...", nav_summary_B: "...", nav_event_type_B: "...", nav_utm_source_B: "...", nav_url_B: "...", campaign_metrics_day: "...", benchmark: "...", feed: "..." };
const out = {};
for (const [k, requestId] of Object.entries(ids)) {
  if (!requestId) continue;
  try { const r = await tools.call_tool({ capabilityId: "check_resource", input: { requestId } }); out[k] = { status: r.status, url: r.downloadUrl || null, error: r.errorMessage || null, rows: r.metadata?.rowCount ?? null }; }
  catch (e) { out[k] = { error: String(e.message || e) }; }
}
return out;
```

Repita até não haver `queued`/`processing` (espere 30 a 60 segundos entre tentativas, uma chamada por vez; nunca dispare a exportação de novo). `metadata.rowCount` costuma vir vazio: conte as linhas depois de baixar. `failed` com `No Meta Ads/Google Ads/GA4 credentials found` é integração não conectada: registre na tabela de fontes e siga. Depois, **em até 10 minutos**:

```bash
python3 scripts/download_exports.py adstart-crm-workspace/<slug>/performance-<periodo>/data \
  orders="URL" order_items="URL" ga4_channels="URL" ga4_funnel="URL" ga4_devices="URL" \
  ga4_landing_organic_A="URL" ga4_landing_organic_B="URL" ga4_sources="URL" meta_ads="URL" google_ads="URL" \
  nav_summary_A="URL" nav_event_type_A="URL" nav_utm_source_A="URL" nav_url_A="URL" \
  nav_summary_B="URL" nav_event_type_B="URL" nav_utm_source_B="URL" nav_url_B="URL" \
  campaign_metrics_day="URL" benchmark="URL" feed="URL"
```

Se uma URL expirar (HTTP 403), chame `check_resource` de novo para o mesmo `requestId`: ele devolve uma URL nova.

## 3. Contrato de arquivos que `scripts/analyze_performance.py` lê

Todos opcionais; o script usa o que existir e lista o que faltou. Nomes exatos:

| Arquivo | Origem | Observação |
|---|---|---|
| `manifest.json` | montado na chamada 1 | `periods`, `ga4` (dimensões e métricas por arquivo, na ordem pedida), `requestIds`, `sector`, `listed_at`. Sem ele, o script só lê GA4 se `row_json` vier com nomes |
| `orders.csv` | `ecommerce_orders` | todos os status; `order_time` UTC |
| `order_items.csv` | `ecommerce_order_products` | `paid_price` tratado como preço unitário pago (premissa) |
| `ga4_channels.csv`, `ga4_channels_yoy.csv`, `ga4_funnel.csv`, `ga4_devices.csv`, `ga4_landing_organic_A.csv`, `ga4_landing_organic_B.csv`, `ga4_sources.csv` | `ga4_data` | coluna `row_json`; `date` como `AAAAMMDD`; `ga4_sources` é o fallback de mídia por origem/mídia |
| `meta_ads.csv` | `meta_ads_data` | coluna `result_json`; `actions`/`action_values` como listas |
| `google_ads.csv` | `google_ads_data` | coluna `result_json`; chaves camelCase ou snake_case |
| `nav_summary_A.csv` ... `nav_url_B.csv` | `navigation_event_metrics` | um por período e agrupamento |
| `campaign_metrics_day.csv` | `message_campaign_metrics` (`campaign_day`) | data por `account_timezone_year/month/day` |
| `campaigns.json` | `list_message_campaigns` | array projetado |
| `inventory.json` | `list_product_inventory` | `{ total, items[] }` |
| `feed.csv` | `product_feed_items` | `availability`, `item_status`, `price_amount` |
| `benchmark.csv` | `benchmark_snapshots` | 12 meses |
| `kb_suggestions.json` | `list_knowledge_base_suggestions` | `name`, `reason` |
| `categories.csv` | do usuário ou do dossiê | `product_id,category` (opcional) |

## 4. Rodar

```bash
python3 scripts/analyze_performance.py <pasta data> --period 2026-09-01 2026-09-30 --compare 2026-08-01 2026-08-31 --yoy 2025-09-01 2025-09-30 --margin 0.45
```

Sem `--period`/`--compare`, o script lê `manifest.json`. Saídas `performance.json` e `performance.md` na pasta acima de `data/` (ou `--out`).
