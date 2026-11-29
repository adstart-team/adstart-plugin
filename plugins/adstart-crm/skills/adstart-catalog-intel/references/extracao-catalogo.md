# Extração do catálogo: feed, estoque, cruzamento e usabilidade

Tudo via `execute` do MCP da Adstart com o `businessId` da loja escolhida e `await tools.call_tool({ capabilityId, input })`. Projete o `return` sempre: um feed de 5.000 itens com descrição completa passa de 5 MB. Os campos abaixo foram conferidos com `get_schema` e com chamadas reais em 16 out 2026.

## Sumário

1. Feeds e itens (query paginada)
2. Teste de usabilidade do feed
3. Estoque paginado
4. Cruzamento feed × estoque × dossiê
5. Exportação `product_feed_items` (CSV) para saúde do feed
6. Ler o `analysis.json`

## 1. Feeds e itens

```js
const out = { feeds: [], items: [] };
const feeds = await tools.call_tool({ capabilityId: "list_product_feeds", input: {} });
for (const fd of feeds.productFeeds || []) {
  out.feeds.push({ id: fd.id, name: fd.name, status: fd.status, format: fd.format, currency: fd.currency, feedUrl: fd.feedUrl, updatedAt: fd.updatedAt });
  if (fd.status !== "active") continue;
  let page = 1, total = 0;
  do {
    const r = await tools.call_tool({ capabilityId: "list_product_feed_items", input: { feedId: fd.id, page, recordsPerPage: 50 } });
    total = r.pagination.total;
    for (const i of r.items) out.items.push({ feedId: fd.id, itemId: i.itemId, title: i.title, price: i.priceAmount, salePrice: i.salePriceAmount, currency: i.priceCurrency, image: i.imageLink, link: i.link, availability: i.availability, brand: i.brand, productType: i.productType, category: i.googleProductCategory, status: i.status });
    page++;
  } while (out.items.length < total && page <= 40);
  out.feeds[out.feeds.length - 1].total = total;
}
return out;
```

Acima de 2.000 itens, faça chamadas por faixa de página (`page` 1 a 40, 41 a 80) ou busque só o que o dossiê precisa com `search` (busca por `itemId`, título ou descrição): `{ feedId, search: "<nome do produto>", recordsPerPage: 10 }`. Para um item exato, `get_product_feed_item` com `{ feedId, itemId }` devolve `item` ou `null`.

## 2. Teste de usabilidade

Rode sobre `out.items` (no próprio `execute` ou em Python local). Os padrões são os mesmos que `adstart-business-360` usa para `inventory.feed.usable`, com a checagem de domínio a mais.

```js
const storeHost = (new URL("<websiteUrl>")).hostname.replace(/^www\./, "");
const TEST = /e2e|teste|\btest\b|\bqa\b|sample|dummy|lorem/i;
const PLACEHOLDER = /placehold\.co|example\.com|via\.placeholder|picsum\.photos|dummyimage|placeholder/i;
const host = u => { try { return new URL(u).hostname.replace(/^www\./, ""); } catch { return null; } };
const classify = it => {
  const reasons = [];
  if (TEST.test(`${it.title || ""} ${it.brand || ""}`)) reasons.push("título/marca de teste");
  if (!it.image) reasons.push("sem imagem"); else if (PLACEHOLDER.test(it.image)) reasons.push("imagem placeholder");
  if (!it.link) reasons.push("sem link"); else if (PLACEHOLDER.test(it.link) || (storeHost && host(it.link) && !host(it.link).endsWith(storeHost))) reasons.push("link fora da loja");
  if (!(it.price > 0)) reasons.push("preço inválido");
  const real = reasons.length === 0;
  const inStock = (it.availability || "").toUpperCase() === "IN_STOCK";
  return { ...it, real, inStock, reasons };
};
const items = out.items.map(classify);
const real = items.filter(i => i.real), realInStock = real.filter(i => i.inStock);
const verdict = realInStock.length >= 3 && (real.length - realInStock.length) / Math.max(real.length, 1) <= 0.3 ? "usável" : real.length >= 3 ? "parcial" : "inutilizável";
```

Guarde `items` com `real`, `inStock` e `reasons` em `adstart-crm-workspace/<slug>/catalog/feed_items.json`: é a lista que a seção "Feed" do arquivo de saída resume e que as peças consultam.

## 3. Estoque paginado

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

`total: 0` → grave `{ "total": 0, "items": [] }` e marque estoque como "não disponível". Para um produto específico, `{ search: "<nome>" }` ou `{ platformSkuId: "<sku>" }` evita paginar tudo. O arquivo `adstart-crm-workspace/<slug>/data/inventory.json` do dossiê tem o mesmo formato; se existir e tiver menos de 24 horas, reaproveite.

## 4. Cruzamento

Três chaves, nesta ordem, cada uma só para o que a anterior não casou; registre a cobertura (`casados / itens reais do feed`):

1. `inventory.sku == feed.itemId` (feeds gerados por SKU)
2. `inventory.product == feed.itemId` (feeds gerados por produto; some o saldo das variações)
3. nome normalizado: `strip_accents(lower(trim(feed.title))) == strip_accents(lower(trim(inventory.name)))`

Com o dossiê: `analysis.json → categories.top_products_by_revenue[].product_id` é o `ecommerce_product_id` dos itens de pedido; casa com `inventory.product` (chave 2) e, quando o feed é por produto, com `feed.itemId`. Pares de afinidade usam `affinity.pairs[].a` e `.b` (mesmos ids) e `a_name`/`b_name` para o casamento por nome.

Saldo por produto = soma dos `qty` das variações com `status = ACTIVE`; `qty` null em qualquer variação → "parcialmente desconhecido". Cobertura abaixo de 50% é lacuna de integração (ids diferentes): diga no arquivo e trate estoque como desconhecido para os não casados.

## 5. Exportação CSV do feed (saúde)

Quando precisar contar itens inválidos ou ausentes (a query só lista ativos):

```js
const r = await tools.call_tool({ capabilityId: "product_feed_items", input: { feedId: "<id>" } });   // sem itemStatus: todos
return { requestId: r.requestId, status: r.status };
```

Depois `check_resource({ requestId })` até `completed` e baixe o `downloadUrl` em 10 minutos. Colunas: `item_id, title, availability, price_amount, price_currency, brand, condition, item_status (active|invalid|missing), validation_errors, last_seen_at, updated_at`. Sem imagem e sem link: serve para saúde, não para peça.

## 6. Ler o `analysis.json`

```python
import json, sys
a = json.load(open(sys.argv[1]))
cp, af, inv = a.get("categories", {}), a.get("affinity", {}), a.get("inventory", {})
top_rev = cp.get("top_products_by_revenue", [])   # product_id, name, revenue, orders, units, avg_price
top_ord = cp.get("top_products_by_orders", [])
entry = cp.get("entry_products", [])              # product_id, name, first_orders
repurchase = cp.get("repurchase_products", [])    # product_id, name, repeat_orders
pairs = [p for p in af.get("pairs", []) if p["lift"] >= 1.2 and p["orders_together"] >= 3]
stockout = inv.get("stockout_with_demand", [])     # sku, product, name, variant, qty, units_window, last_sale, price, lost_revenue_30d
idle = inv.get("idle_stock", [])                   # sku, product, name, variant, qty, price, stock_value
feed_health = inv.get("feed")                      # items, availability, status, invalid_or_inactive, test_like_items, usable
```

Rode com `python3 -I` e passe o caminho do `analysis.json` como argumento.
