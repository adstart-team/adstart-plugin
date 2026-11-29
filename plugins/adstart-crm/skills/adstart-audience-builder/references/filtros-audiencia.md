# Contrato de `filters` (AudienceFilters)

Espelho do que `get_audience_filter_catalog` devolve, com o que foi **testado em 16 out 2026** numa conta de teste via `preview_audience_customers`. O catálogo manda quando divergir; esta referência existe para você não gastar uma rodada descobrindo que o validador rejeita um shape que o próprio catálogo exemplifica.

## Sumário

1. Forma geral
2. Seção `customer`
3. Seção `orders`
4. Relação `orders` (condições no mesmo pedido)
5. Seção `events` e a relação `events` (rejeitada)
6. Seção `engagement`
7. Audiências da CDP (`source: custom_object`)
8. O que passa e o que falha (tabela de testes)
9. Resposta do preview e da audiência

## 1. Forma geral

```
filters: Array<Filter | Filter[]>
Filter:  { key, operator: "and" | "or", conditions: [{ operator, value, unit? }] }
```

- Itens do array externo são combinados com **AND**. Um array interno (`[[f1, f2]]`) é um grupo **OR** no mesmo nível.
- `operator` do filtro combina as `conditions` internas (`and` | `or`). Para a maioria das chaves com uma condition só, use `"and"`.
- `condition.value` é **string sempre**: `"30"`, `"true"`, `"2026-05-01T00:00:00.000Z"`. Número cru é rejeitado antes de executar ("filters: valor inválido").
- Limites do backend: 15 itens por grupo, profundidade 2, 1 relação de produtos por relação de pedidos, janela máxima de 3650 dias.
- Operadores vistos: `equal`, `notEqual`, `contains`, `notContains`, `startsWith`, `endsWith`, `gte`, `lte`, `inLast` (só em relações, com `unit`).

## 2. Seção `customer`

| key | valueType | operadores | valores / notas |
|---|---|---|---|
| `rfm` | rfmCategory | `equal` | `champion`, `loyal`, `potentialloyalist`, `new`, `promising`, `needsAttention`, `aboutToSleep`, `cantLooseThem`, `atRisk`, `hibernating`. Valor fora da lista devolve 0 sem erro. OR entre categorias: até 2 categorias por audiência (grupo OR ou `operator: "or"`, ambos ok); 3 ou mais derrubam o backend em qualquer forma |
| `customerTag` | string | `equal`, `contains`, `notContains`, `startsWith`, `endsWith` | compare com `label`/`slug` de `list_customer_tags` |
| `gender` | customerGender | `equal`, `notEqual` | `male`, `female`, `unknown` |
| `documentType` | customerDocumentType | `equal`, `notEqual` | `cpf`, `cnpj`, `unknown` (útil para separar B2B) |
| `customerCity` | string | `equal`, `notEqual` | ignora caixa e espaços; preserva acentos |
| `customerState` | string | `equal`, `notEqual`, `contains`, ... | UF (`SP`). Várias UFs: `operator: "or"` com várias conditions (verificado em audiência existente) |
| `hasAppInstalled` | booleanString | `equal` | só `"true"` |
| `birthdayToday` / `birthdayMonth` | booleanString | `equal` | `"true"` |

## 3. Seção `orders` (agregados por cliente)

| key | valueType | operadores | notas |
|---|---|---|---|
| `purchaseDate` | isoDate | `gte`, `lte` | comprou no intervalo (UTC com `Z`) |
| `lastPurchaseDate` | isoDate | `gte`, `lte` | data da última compra |
| `notPurchasedDate` | isoDate | `gte`, `lte` | sem compra no intervalo |
| `neverPurchased` | booleanString | `equal` | `"true"`: leads (cadastro sem pedido) |
| `hasEcommerceOrder` / `hasMarketplaceOrder` | booleanString | `equal` | `"true"` |
| `orderPlatformStatus` | string | `equal` | status bruto da plataforma (ex.: `Entregue`) |
| `orderPaymentMethodName` | string | `equal` | método bruto (ex.: `Pix`) |
| `purchasedDaysAgo` | positiveIntegerString | `equal` | comprou nos últimos N dias |
| `notPurchasedDaysAgo` | positiveIntegerString | `equal` | não comprou nos últimos N dias |
| `averageTicket` | numericString | `gte`, `lte` | ticket médio |
| `totalOrderValue` | numericString | `gte`, `lte` | soma comprada (M do RFM) |
| `totalOrdersCount` | numericString | `gte`, `lte` | nº de pedidos (F). `gte "1"` + `lte "1"` no mesmo filtro = exatamente 1 |
| `purchaseProductSku` / `purchaseProductName` | string | `equal`, `contains`, ... | SKU/nome comprado, sem janela |
| `purchaseProductCategory` | string | `equal` | categoria enviada pela plataforma; 0 em loja sem categoria |
| `purchaseProductPlatformSkuId` / `purchaseProductPlatformId` | string | `equal`, `contains`, ... | ids da plataforma |

Faixa de recência: `purchasedDaysAgo "45"` + `notPurchasedDaysAgo "7"` = comprou entre 8 e 45 dias atrás (os dois no array externo; verificado em audiência existente "Winback90": `notPurchasedDaysAgo 90` + `purchasedDaysAgo 180`).

## 4. Relação `orders` (condições verdadeiras no mesmo pedido)

```json
{ "type": "relation", "relation": "orders", "quantifier": "some", "filters": [
  { "key": "status", "operator": "and", "conditions": [{ "operator": "equal", "value": "approved" }] },
  { "key": "date", "operator": "and", "conditions": [{ "operator": "inLast", "value": "60", "unit": "days" }] },
  { "type": "relation", "relation": "products", "quantifier": "some", "filters": [
    { "key": "productName", "operator": "and", "conditions": [{ "operator": "contains", "value": "vestido" }] }
  ] }
] }
```

- Campos do pedido: `status`, `origin`, `platformStatus`, `paymentMethodName` (categóricos), `paidAmount`, `itemsCount` (numéricos), `date` (`inLast` com `unit` em `minutes`, `hours`, `days`, `months`).
- Campos de produto (`productName`, `skuName`, `platformProductId`, `platformSkuId`, `quantity`, `paidPrice`) **só dentro da sub-relação `products`**. Direto na relação `orders` o validador rejeita (testado).
- É o único jeito de dizer "comprou o produto X nos últimos N dias". A chave simples `purchaseProductName` não tem janela.
- `status` com `or` e várias conditions (`approved`, `delivered`) passou no validador.

## 5. Seção `events` e a relação `events`

Chaves simples (sem janela de tempo):

| key | valueType | operadores | notas |
|---|---|---|---|
| `page_viewed` | string | `equal`, `notEqual`, `contains` | URL ou identificador (`/sale`) |
| `product_viewed` | string | idem | nome/identificador do produto |
| `category_viewed` / `brand_viewed` | string | idem | categoria ou marca visualizada |
| `view_cart`, `added_to_cart`, `removed_from_cart`, `added_shipping_info`, `added_payment_info`, `purchase` | booleanString | `equal` | `"true"` |
| `payment_method_selected` | string | `equal` | ex.: `pix` |

A relação `{ type: "relation", relation: "events", quantifier: "some", filters: [eventType, date inLast | brand | searchTerm] }` que o `filterContract` descreve foi **rejeitada pelo validador de entrada em todas as variações** (só `eventType`; `eventType` + `date`; `eventType` + `brand`; o exemplo "Busca por termo" do próprio catálogo; dentro de grupo). Até o backend corrigir, navegação e busca só pelas chaves simples, e a janela de tempo fica por conta da campanha (gatilho `cart` ou `unauthenticatedDevice` no `adstart-journey-builder`). Reteste de tempos em tempos com o exemplo do catálogo.

## 6. Seção `engagement` (email)

| key | operadores | notas |
|---|---|---|
| `emailOpenedDaysAgo` | `equal` | abriu email nos últimos N dias |
| `emailClickedDaysAgo` | `equal` | clicou nos últimos N dias |
| `emailNotOpenedDaysAgo` | `equal` | não abriu nos últimos N dias (inclui quem nunca recebeu) |
| `emailNotClickedDaysAgo` | `equal` | não clicou nos últimos N dias |

Cuidado com `emailNotOpenedDaysAgo` sozinho: inclui clientes que nunca receberam email. Para sunset, combine com `notPurchasedDaysAgo` e, se possível, com `totalOrdersCount gte "1"` ou `neverPurchased`.

## 7. Audiências da CDP (`source: "custom_object"`)

```json
{ "source": "custom_object", "customObjectDefinitionId": "standard_customer_object",
  "filters": [ { "type": "field", "apiName": "email_optin", "operator": "equals", "value": true } ] }
```

- `list_custom_object_audience_sources` lista só objetos ativos; `sources[].id` é o `customObjectDefinitionId`, `sources[].fields[].fieldApiName` são as `apiName` válidas, com `scalarFieldType` e `enumOptions`.
- Operadores: `equals`, `contains`, `gte`, `lte`, `in`. Aqui `value` segue o tipo do campo (`true`, `2`, `["customer","emailResubscribe"]` com `in`). Array interno = grupo OR.
- `standard_customer_object` (verificado): `rfm_category_label` (enum: `champion`, `loyal`, `potentialLoyalist`, `new`, `promising`, `needAttention`, `aboutToSleep`, `cantLoose`, `atRisk`, `hibernating`; **grafia diferente** do filtro `rfm`), `ltv`, `orders_amount`, `first_ordered_at`, `email`, `phone`, `gender`, `date_of_birth`, `email_optin`, `whatsapp_optin`, `sms_optin`, `app_push_optin`, `*_optin_source` (`systemDefault`, `emailUnsubscribe`, `emailResubscribe`, `emailBusiness`, `customer`, `business`), `*_optin_occurred_at`.
- **Objetos do nicho** (`crianca`, `pet`, `perfil_fitness`, desenhados por `adstart-cdp-model`, `../../../shared/cdp-modelo-de-dados.md`): mesma forma, com o `id` do objeto em `customObjectDefinitionId` e o `fieldApiName` do campo; a audiência nasce nos registros da entidade e a plataforma projeta os clientes relacionados. Filtro por relacionamento dentro da audiência **não está documentado**: confirme com preview que "Criança 3 a 5 anos" devolve os responsáveis antes de prometer. Datas: `gte`/`lte` com ISO.
- É a única forma de montar **listas de consentimento e supressão** (sem opt-in de email, opt-in explícito de WhatsApp com `whatsapp_optin_source in ["customer"]`). Objetos da loja (ex.: `leads`, `pedidos_erp`) aparecem com seus próprios campos.
- O preview devolve `records[]` com `values{}` e `nextCursor`; a amostra traz email e telefone (diferente de `source: customers`).

## 8. O que passa e o que falha (16 out 2026)

| Forma | Resultado |
|---|---|
| `rfm equal "hibernating"` | ok |
| `[[rfm atRisk], [rfm cantLooseThem]]` (grupo OR) + `totalOrderValue gte` | ok |
| `rfm` com `operator: "or"` e 2 conditions | ok |
| `rfm` com `operator: "or"` e 3 conditions | **Falha na chamada ao backend** |
| `[[rfm], [rfm], [rfm]]` (grupo OR com 3) | **Falha na chamada ao backend** |
| `totalOrdersCount gte "1"` + `lte "1"` no mesmo filtro | ok |
| `totalOrdersCount gte 2` (número) | **rejeitado**: value precisa ser string |
| `purchasedDaysAgo "45"` + `notPurchasedDaysAgo "7"` | ok |
| `added_to_cart "true"` + `notPurchasedDaysAgo "7"` | ok (exemplo do catálogo) |
| `product_viewed contains`, `page_viewed contains`, `category_viewed contains` | ok |
| relação `events` (qualquer variação) | **rejeitado pelo validador** |
| relação `orders` com `status` + `date inLast` | ok |
| relação `orders` com `paidAmount gte` + `date inLast 12 months` | ok |
| relação `orders` com `itemsCount` + `origin` | ok |
| relação `orders` com `productName` direto | **rejeitado** |
| relação `orders` com sub-relação `products` (`productName`, `quantity`) | ok |
| `purchaseProductCategory equal` | ok (0 em loja sem categoria) |
| `emailNotOpenedDaysAgo` + `emailNotClickedDaysAgo` + `notPurchasedDaysAgo` | ok |
| `customerTag contains` | ok (use tags reais) |
| CDP `standard_customer_object` com `rfm_category_label`, `gdpr_optin`, `orders_amount gte 2` | ok |

## 9. Resposta do preview e da audiência

- `preview_audience_customers` (`source: customers`): `{ total, customers: [{ id, fullName, ordersAmount, ltv, ecommerceApprovedLtv, rfmCategory, customerTags }] }`. Sem email, telefone, pedidos ou endereço. `recordsPerPage` de 1 a 20, `page` zero-based.
- `create_audience`: `{ audienceId }`.
- `get_audience` / `list_audiences`: `{ id, name, source, customObjectDefinitionId, filters, customersCount, aggregationStatus (READY quando terminou), aggregationTotalCount, aggregationProcessedCount, createdAt, updatedAt }`. `list_audiences` não pagina: projete.
