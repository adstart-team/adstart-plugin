# Catálogo de filtros de audiência (source `customers`)

Cópia comentada do que `get_audience_filter_catalog` devolveu em 16 out 2026 (`schemaName: AudienceFilters`, 42 filtros em 4 seções), com o uso de CRM de cada filtro e o resultado dos testes de validação com `preview_audience_customers`. Confira o catálogo ao vivo no começo de cada sessão (seção 1 de `audiencias-padrao.md`): se aparecer uma key que não está aqui, ela vale e esta página fica desatualizada.

## Sumário

1. Contrato: forma dos filtros e regras
2. Seção `customer`
3. Seção `orders`
4. Seção `events`
5. Seção `engagement`
6. Relação `orders` (e `products` aninhada)
7. Relação `events` (documentada, rejeitada)
8. Do dossiê para os filtros
9. Formas testadas: o que validou e o que não

## 1. Contrato

`filters` é `Array<AudienceFilter | AudienceFilter[]>`. Cada filtro simples é `{ key, operator, conditions }`, onde `operator` (`and` | `or`) combina as `conditions` internas e cada condition é `{ operator, value }` com **`value` sempre string**, mesmo para número e booleano. Um item que é uma lista `[f1, f2]` é um grupo de alternativas (OR) no mesmo nível. Filtros no nível de cima se combinam com AND. Limites: 15 itens por grupo, profundidade 2, 1 relação `products` por filtro relacional, janela de data até 3650 dias.

Fluxo que o próprio catálogo recomenda (`lifecycle`): `get_audience_filter_catalog` → `list_customer_tags` → `preview_audience_customers` → `create_audience` → `get_audience`. Esta skill para no preview.

## 2. Seção `customer`

| key | Operadores | Valor | Uso em CRM |
|---|---|---|---|
| `rfm` | `equal` | `champion`, `loyal`, `potentialloyalist`, `new`, `promising`, `needsAttention`, `aboutToSleep`, `cantLooseThem`, `atRisk`, `hibernating` | contagem nativa por categoria; até 2 categorias por filtro (`operator: "or"`) ou por grupo OR; 3 ou mais derrubam o backend. Valor fora da lista é aceito e devolve 0 |
| `customerTag` | `equal`, `contains`, `notContains`, `startsWith`, `endsWith` | texto (slug ou label) | VIP manual, origem (popup, app), exclusões; confira em `list_customer_tags` |
| `gender` | `equal`, `notEqual` | `male`, `female`, `unknown` | segmentar coleção; `unknown` costuma ser a maioria |
| `documentType` | `equal`, `notEqual` | `cpf`, `cnpj`, `unknown` | separar B2B (CNPJ) de B2C |
| `customerCity` | `equal`, `notEqual` | texto, ignora caixa, preserva acento | retirada em loja, evento local |
| `customerState` | `equal`, `notEqual`, `contains`, `notContains`, `startsWith`, `endsWith` | UF | frete regional, prazo; várias UFs = `operator: "or"` |
| `hasAppInstalled` | `equal` | `"true"` (só afirmativo) | audiência de push |
| `birthdayToday` | `equal` | `"true"` | jornada diária de aniversário |
| `birthdayMonth` | `equal` | `"true"` | campanha mensal de aniversariantes |

## 3. Seção `orders`

| key | Operadores | Valor | Uso em CRM |
|---|---|---|---|
| `purchaseDate` | `gte`, `lte` | ISO UTC com `Z` | comprou num intervalo fixo (campanha passada, Black Friday) |
| `lastPurchaseDate` | `gte`, `lte` | ISO UTC com `Z` | última compra antes/depois de uma data |
| `notPurchasedDate` | `gte`, `lte` | ISO UTC com `Z` | sem compra desde uma data |
| `neverPurchased` | `equal` | `"true"` | Leads (cadastro sem pedido) |
| `hasEcommerceOrder` | `equal` | `"true"` | compradores do site |
| `hasMarketplaceOrder` | `equal` | `"true"` | compradores de marketplace (sem email útil, em geral) |
| `orderPlatformStatus` | `equal` | status **bruto** da plataforma ("Entregue") | pedido com problema; precisa da lista de status da loja |
| `orderPaymentMethodName` | `equal` | nome bruto ("Pix") | boleto/Pix pendente, parcelamento |
| `purchasedDaysAgo` | `equal` | inteiro positivo em string | comprou nos últimos N dias (recência ≤ N) |
| `notPurchasedDaysAgo` | `equal` | inteiro positivo em string | não comprou nos últimos N dias (recência > N); também a supressão "comprou há 7 dias" |
| `averageTicket` | `gte`, `lte` | número em string | faixa de ticket |
| `totalOrderValue` | `gte`, `lte` | número em string | M (monetário acumulado) |
| `totalOrdersCount` | `gte`, `lte` | número em string | F (frequência); "exatamente 1" = `gte 1` e `lte 1` no mesmo filtro |
| `purchaseProductSku` | `equal`, `contains`, `notContains`, `startsWith`, `endsWith` | texto | comprou SKU |
| `purchaseProductName` | idem | texto | comprou produto A (cross-sell); `notContains` B para "não comprou B" (confira o total com e sem) |
| `purchaseProductCategory` | `equal` | texto | só funciona se a integração manda categoria; os itens de pedido do CSV não trazem |
| `purchaseProductPlatformSkuId` | idem de SKU | id | mais preciso que nome |
| `purchaseProductPlatformId` | idem | id do produto na plataforma (`ecommerce_product_id` do dossiê) | cross-sell por id |

## 4. Seção `events`

| key | Operadores | Valor | Uso em CRM |
|---|---|---|---|
| `page_viewed` | `equal`, `notEqual`, `contains` | trecho de URL | visitou /sale, /lancamentos |
| `product_viewed` | `equal`, `notEqual`, `contains` | trecho do produto; `""` casa qualquer visualização | navegou sem comprar |
| `view_cart` | `equal` | `"true"` | viu o carrinho |
| `added_shipping_info` | `equal` | `"true"` | chegou ao frete |
| `added_payment_info` | `equal` | `"true"` | chegou ao pagamento (checkout abandonado) |
| `added_to_cart` | `equal` | `"true"` | carrinho |
| `removed_from_cart` | `equal` | `"true"` | desistiu de item |
| `purchase` | `equal` | `"true"` | evento de compra rastreado |
| `brand_viewed` | `equal`, `notEqual`, `contains` | marca | interesse por marca |
| `category_viewed` | `equal`, `notEqual`, `contains` | categoria | interesse por categoria |
| `payment_method_selected` | `equal` | `pix`, etc. | escolheu Pix e não pagou |

Nenhum filtro simples de evento tem janela de tempo: "adicionou ao carrinho" pode ter sido há um ano. Combine com `notPurchasedDaysAgo` e `purchasedDaysAgo` e avise. Esses filtros dependem do SDK da loja capturar o evento (dossiê, seção 9, `tracking_captures_cart`).

## 5. Seção `engagement`

| key | Operadores | Valor | Uso em CRM |
|---|---|---|---|
| `emailOpenedDaysAgo` | `equal` | N em string | engajados (abriu nos últimos N dias) |
| `emailClickedDaysAgo` | `equal` | N | clicadores |
| `emailNotOpenedDaysAgo` | `equal` | N | sunset, limpeza |
| `emailNotClickedDaysAgo` | `equal` | N | reengajamento |

## 6. Relação `orders`

Use quando duas ou mais condições precisam valer **no mesmo pedido**. Forma validada:

```json
{ "type": "relation", "relation": "orders", "quantifier": "some", "filters": [
  { "key": "paidAmount", "operator": "and", "conditions": [{ "operator": "gte", "value": "300" }] },
  { "key": "date", "operator": "and", "conditions": [{ "operator": "inLast", "value": "6", "unit": "months" }] }
] }
```

Campos do pedido: categóricos `status` (valor normalizado: `approved`), `origin` (`ecommerce`), `platformStatus`, `paymentMethodName`; numéricos `paidAmount`, `itemsCount`; temporal `date` com `inLast` e `unit` em `minutes`, `hours`, `days`, `months`. Produto do pedido: relação `products` aninhada (uma por filtro) com `productName`, `skuName`, `platformProductId`, `platformSkuId` (texto) e `quantity`, `paidPrice` (numérico):

```json
{ "type": "relation", "relation": "orders", "quantifier": "some", "filters": [
  { "key": "date", "operator": "and", "conditions": [{ "operator": "inLast", "value": "90", "unit": "days" }] },
  { "type": "relation", "relation": "products", "quantifier": "some", "filters": [
    { "key": "platformProductId", "operator": "and", "conditions": [{ "operator": "equal", "value": "123" }] } ] }
] }
```

## 7. Relação `events` (documentada, rejeitada)

O `filterContract.eventRelation` descreve `{ type: "relation", relation: "events", quantifier: "some", filters: [eventFilter, dateFilter] }` com `date` + `inLast`, `brand` em `product_viewed`/`purchase` e `searchTerm` em `search`. Em 16 out 2026 **todas** as variantes foram rejeitadas antes de executar ("filters: valor inválido"): com `eventType`, com a key do evento, com e sem `date`, com `brand`, e o exemplo literal "Busca por termo" do catálogo. Até o backend corrigir, não há como filtrar evento por janela de tempo nem por termo de busca; use os filtros simples da seção 4 e registre a limitação na observação da audiência.

## 8. Do dossiê para os filtros

| Dossiê (`analysis.json`) | Filtro |
|---|---|
| Recência ≤ 1,5 × C (Novo, Fiel, Campeão) | `purchasedDaysAgo` = `round(1.5 × C)` |
| 1,5 × C < Recência ≤ 3 × C (Em risco) | `notPurchasedDaysAgo` = `round(1.5 × C)` **e** `purchasedDaysAgo` = `round(3 × C)` |
| Recência > 3 × C (Hibernando) | `notPurchasedDaysAgo` = `round(3 × C)` e `hasEcommerceOrder` = `"true"` |
| F = 1 / F ≥ 2 / F ≥ 3 | `totalOrdersCount` `gte`+`lte` 1 / `gte 2` / `gte 3` |
| M no top 20% | `totalOrderValue gte <P80 de monetary em rfm_per_customer.json>` |
| `high_value_at_risk` | Em risco + (`totalOrdersCount gte 3` **ou** `totalOrderValue gte P80`), como grupo `[ ... ]` |
| Leads sem compra | `neverPurchased = "true"` |
| Janelas de 2ª compra (`cohorts.recommended_second_purchase_windows`) | `totalOrdersCount` 1..1, `purchasedDaysAgo` = `last_call_days`, `notPurchasedDaysAgo` = `touch_1_days` |
| Comprou produto A (afinidade) | `purchaseProductPlatformId equal <a>` ou `purchaseProductName contains <a_name>` |

## 9. Formas testadas

Validaram (total devolvido): filtros simples de todas as seções; `totalOrdersCount` com duas conditions (`gte`/`lte`); `rfm` com `operator: "or"` e 2 conditions; grupo `[rfm, rfm]` com dois itens; `customerState` com `operator: "or"`; relação `orders` com `paidAmount`+`date`, `status`+`date`, `itemsCount`+`date`, `origin`, e com `products` aninhada; `customerTag contains`; `birthdayMonth`; `neverPurchased`; `hasAppInstalled`; sunset (`notPurchasedDaysAgo` + `emailNotOpenedDaysAgo`).

Rejeitadas ("filters: valor inválido"): qualquer relação `events`; relação `orders` com `productName` direto nos filtros do pedido (precisa de `products` aninhada). Falhou no backend ("Falha na chamada ao backend"): grupo `[rfm, rfm, rfm]` com três itens e também `rfm` com `operator: "or"` e 3 conditions; limite a 2 categorias.
