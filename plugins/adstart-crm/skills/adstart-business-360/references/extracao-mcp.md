# Extração pelo MCP: código e formatos de arquivo

Tudo via `execute` do MCP da Adstart com o `businessId` da loja escolhida. Dentro do código: `await tools.call_tool({ capabilityId, input })`. Projete o `return` sempre. Os quirks gerais (datas UTC com `Z`, exportações assíncronas, `groupBy` aceitos) estão em `../../../shared/mcp-fontes.md`; aqui só o que esta skill roda, na ordem.

## 1. Disparar exportações e ler queries leves (uma chamada)

```js
const now = new Date();
const iso = d => d.toISOString();
const daysAgo = n => new Date(now.getTime() - n * 86400000);
const START_ORDERS = iso(daysAgo(730));   // 24 meses
const START_RECENT = iso(daysAgo(90));    // navegação e campanhas
const END = iso(now);
const out = { exports: {}, queries: {} };
const exp = async (k, capabilityId, input) => { try { const r = await tools.call_tool({ capabilityId, input }); out.exports[k] = { requestId: r.requestId, status: r.status }; } catch (e) { out.exports[k] = { error: String(e.message || e) }; } };
const q = async (k, capabilityId, input, proj) => { try { const r = await tools.call_tool({ capabilityId, input }); out.queries[k] = proj(r); } catch (e) { out.queries[k] = { error: String(e.message || e) }; } };

await exp("ecommerce_orders", "ecommerce_orders", { startDate: START_ORDERS, endDate: END });
await exp("ecommerce_order_products", "ecommerce_order_products", { startDate: START_ORDERS, endDate: END });
await exp("customers", "customers", {});
await exp("product_feed_items", "product_feed_items", {});
await exp("navigation_summary", "navigation_event_metrics", { startDate: START_RECENT, endDate: END, groupBy: "summary" });
await exp("navigation_event_type", "navigation_event_metrics", { startDate: START_RECENT, endDate: END, groupBy: "event_type" });
await exp("navigation_url", "navigation_event_metrics", { startDate: START_RECENT, endDate: END, groupBy: "url", limit: 300 });
await exp("message_campaign_metrics", "message_campaign_metrics", { startDate: START_RECENT, endDate: END, groupBy: "campaign" });
await exp("ga4", "ga4_data", { dimensions: [{ name: "date" }, { name: "sessionDefaultChannelGroup" }], metrics: [{ name: "sessions" }, { name: "totalRevenue" }, { name: "transactions" }], dateRanges: [{ startDate: "90daysAgo", endDate: "yesterday" }], limit: 5000 });

await q("feeds", "list_product_feeds", {}, r => (r.productFeeds || []).map(f => ({ id: f.id, name: f.name, status: f.status, currency: f.currency })));
await q("inventory_page1", "list_product_inventory", { page: 1, recordsPerPage: 50 }, r => ({ total: r.pagination.total, totalPages: r.pagination.totalPages }));
await q("campaigns", "list_message_campaigns", {}, r => (r.messageCampaigns || []).map(c => ({ id: c.id, name: c.name, status: c.status, trigger: c.trigger, scheduling: c.scheduling, audienceId: c.audienceId, firstSentAt: c.firstSentAt, createdAt: c.createdAt })));
await q("audiences", "list_audiences", {}, r => ({ total: (r.audiences || []).length, top: (r.audiences || []).sort((a, b) => (b.customersCount || 0) - (a.customersCount || 0)).slice(0, 15).map(a => ({ id: a.id, name: a.name, customersCount: a.customersCount })) }));
await q("tags", "list_customer_tags", {}, r => (r.customerTags || []).map(t => ({ id: t.id, label: t.label })));
await q("kb_quality", "get_knowledge_base_quality", {}, r => { const root = r.quality || r; return { overallScore: root.overallScore, pendingCount: root.pendingCount, scores: (root.bases || []).map(b => [b.knowledgeBaseId, b.score]) }; });
await q("knowledge_bases", "list_knowledge_bases", {}, r => (r.knowledgeBases || []).map(k => ({ id: k.id, name: k.name, purpose: k.purpose, keywords: k.keywords, content: (k.content || "").slice(0, 400) })));
return out;
```

Para `list_message_campaigns`, os únicos `statuses` aceitos são `active`, `paused`, `in-edition` e `deleted`; sem o campo, `deleted` fica de fora. Se o número vier muito diferente do que o usuário espera, repita com `statuses: ["active","paused","in-edition"]` e registre os dois totais.

Se `knowledge_bases` estourar o tamanho da resposta (lojas com centenas de bases), corte `content` para 200 caracteres ou devolva em duas chamadas (`slice(0, 60)` e `slice(60)`).

## 2. Checar e baixar

```js
const ids = { ecommerce_orders: "...", ecommerce_order_products: "...", customers: "...", product_feed_items: "...", navigation_summary: "...", navigation_event_type: "...", navigation_url: "...", message_campaign_metrics: "...", ga4: "..." };
const out = {};
for (const [k, requestId] of Object.entries(ids)) {
  if (!requestId) continue;
  const r = await tools.call_tool({ capabilityId: "check_resource", input: { requestId } });
  out[k] = { status: r.status, url: r.downloadUrl || null, error: r.errorMessage || null, expiresAt: r.expiresAt || null };
}
return out;
```

Repita até não haver `queued`/`processing`. Depois, **na mesma janela de 10 minutos**:

```bash
python3 scripts/download_exports.py adstart-crm-workspace/<slug>/data \
  ecommerce_orders="URL" ecommerce_order_products="URL" customers="URL" product_feed_items="URL" \
  navigation_summary="URL" navigation_event_type="URL" navigation_url="URL" message_campaign_metrics="URL" ga4="URL"
```

Exportação `failed` (GA4 sem credencial, por exemplo): não baixe; anote `errorMessage` para a tabela de fontes. Se uma URL expirar, chame `check_resource` de novo para o mesmo `requestId`: ele devolve uma URL nova.

## 3. Queries que viram arquivo

O script lê estes JSONs na pasta `data/`. Grave-os com o conteúdo projetado (Write ou heredoc).

### `inventory.json` (estoque, paginado)

```js
const items = []; let page = 1, total = 0;
do {
  const r = await tools.call_tool({ capabilityId: "list_product_inventory", input: { page, recordsPerPage: 50 } });
  total = r.pagination.total;
  for (const i of r.items) items.push({ sku: i.platformSkuId, product: i.platformProductId, name: i.productName, variant: i.skuName, status: i.skuStatus, qty: i.availableQuantity, updatedAt: i.inventoryUpdatedAt });
  page++;
} while (items.length < total && page <= 40);
return { total, items };
```

Formato: `{ "total": N, "items": [{ "sku", "product", "name", "variant", "status", "qty", "updatedAt" }] }`. Acima de 2000 SKUs, faça chamadas por faixa de páginas e concatene. `total: 0` → grave `{ "total": 0, "items": [] }`; o dossiê marca estoque como indisponível.

### `campaigns.json`

Lista de `{ "id", "name", "status", "trigger", "scheduling", "audienceId", "firstSentAt", "createdAt" }` (a projeção da seção 1). O script usa `id` → `name` para nomear as linhas de métricas e conta ativas por gatilho.

### `knowledge_bases.json`

Lista de `{ "id", "name", "purpose", "keywords", "content", "score" }`. Junte o `score` de `kb_quality.scores` pelo `id` (o script aceita `score: null`). Guarde também `knowledge_base_quality.json` com `{ "overallScore", "pendingCount" }` para citar no dossiê.

### `categories.csv` (opcional, do usuário)

```
product_id,category
123,Calças
124,Casacos
```

`product_id` = `ecommerce_product_id` dos itens de pedido. Sem este arquivo, o script agrupa por marca (`ecommerce_brand_id`) quando a maioria dos itens tem marca, senão pela primeira palavra do nome, e o dossiê diz qual foi.

## 4. Conferência do RFM nativo (opcional)

```js
const cats = ["champion", "loyal", "potentialloyalist", "new", "promising", "needsAttention", "aboutToSleep", "cantLooseThem", "atRisk", "hibernating"];
const out = {};
for (const c of cats) {
  const r = await tools.call_tool({ capabilityId: "preview_audience_customers", input: { source: "customers", recordsPerPage: 1, filters: [{ key: "rfm", operator: "and", conditions: [{ operator: "equal", value: c }] }] } });
  out[c] = r.total;
}
return out;
```

Compare com a tabela de segmentos do dossiê usando a correspondência de `../../../shared/rfm-e-segmentos.md`.

## 5. Dados fora do e-commerce (CDP)

**Inventário para a seção 13 do dossiê**: rode o código de `../../adstart-cdp-model/references/inventario.md` (objetos, schema, `totalRecords`, preenchimento por campo numa amostra de 200, fontes de audiência; sem dado pessoal) e classifique cada objeto como operacional, perfil, entidade ou teste. Cruze com `../../../shared/cdp-por-vertical.md` para listar os campos ★ da vertical que faltam; cada um vira uma linha da seção 11 com esforço "baixo" (formulário) e skill `adstart-cdp-model`.

Lojas com pedidos de ERP, loja física ou marketplace fora da integração têm esses pedidos em objetos da CDP (`list_custom_objects` → `get_custom_object_schema` → `query_custom_object_records`). Não entram no script automaticamente; se o usuário disser que a maior parte da receita está lá, exporte os registros, converta para o formato de `ecommerce_orders.csv` (colunas `order_id, order_time, status, order_total_value, user_email, user_phone`) e concatene antes de rodar o script, registrando a origem na seção de premissas.
