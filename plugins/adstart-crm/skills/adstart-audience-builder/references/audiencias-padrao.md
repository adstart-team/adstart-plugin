# Audiências padrão de e-commerce

Dez audiências que quase toda loja precisa, com os `filters` exatos no contrato verificado (`references/filtros-audiencia.md`). Os números entre `<>` são os que você ajusta por loja: **C** é o ciclo de recompra do dossiê (padrão 60 dias), **M80** é o valor total comprado que separa o top 20% da base (dossiê, seção RFM) e a categoria/termo vem do brief. Cada audiência traz duas formas quando faz sentido: pela categoria RFM nativa (mais simples, depende de a plataforma ter calculado o RFM) e por regras explícitas (sempre funciona, espelha `shared/rfm-e-segmentos.md`).

Todas as audiências promocionais carregam `notPurchasedDaysAgo "7"` (supressão obrigatória de `shared/politica-de-oferta.md`). Audiências de jornada pós-compra não carregam.

## Sumário

0. Status de pedido (uma audiência por status)
1. Novo → 2ª compra
2. Em risco de alto valor
3. Hibernando
4. VIP / Campeão
5. Carrinho sem compra
6. Navegou sem comprar
7. Comprou categoria X
8. Sunset
9. Leads (cadastro sem compra)
10. Supressão e consentimento (CDP)
11. Como testar as dez numa chamada

## 0. Status de pedido (uma audiência por status)

Cinco audiências, uma por status mínimo (aguardando pagamento, aprovado, despachado, entregue, cancelado), para as campanhas de status do `adstart-journey-builder` (grafo 0), porque o MCP não tem gatilho de status de pedido. Nome: `<Loja> | Status | <status como a loja chama>`. Os valores de `status` são os da loja: leia a coluna `status` do CSV de pedidos do dossiê (famílias já vistas: `PAYMENT_PENDING`, `PAYMENT_APPROVED`, `INVOICED`, `DELIVERED`, `CANCELED`) e confirme cada um com um `preview_audience_customers`; valor errado passa em silêncio com `total: 0`. `platformStatus` (o texto bruto da plataforma, ex.: `Entregue`) serve quando a família normalizada não distingue o que a loja precisa (ex.: "saiu para entrega").

```json
{ "type": "relation", "relation": "orders", "quantifier": "some", "filters": [
  { "key": "status", "operator": "and", "conditions": [{ "operator": "equal", "value": "INVOICED" }] },
  { "key": "date", "operator": "and", "conditions": [{ "operator": "inLast", "value": "2", "unit": "days" }] }
] }
```

Janela de 2 dias: curta o bastante para a campanha `newMembersOnly` disparar perto do evento e longa o bastante para a agregação (assíncrona) não perder pedido. Em loja sem pedidos todas voltam 0. Supressões: nenhuma por consentimento (transacional), mas WhatsApp só com opt-in. Registre no brief de cada status a latência observada com um pedido de teste.

## 1. Novo → 2ª compra

Quem comprou uma vez, há mais de 7 dias (o pedido já chegou) e ainda dentro de 1,5 × C. Objetivo: a 2ª compra antes de virar Em risco. Oferta: teto 10% ou frete grátis.

Nome: `<Loja> | Novo | 2ª compra 8-<1,5C>d`

```json
[
  { "key": "totalOrdersCount", "operator": "and", "conditions": [{ "operator": "gte", "value": "1" }, { "operator": "lte", "value": "1" }] },
  { "key": "purchasedDaysAgo", "operator": "and", "conditions": [{ "operator": "equal", "value": "<1,5C: 90>" }] },
  { "key": "notPurchasedDaysAgo", "operator": "and", "conditions": [{ "operator": "equal", "value": "7" }] }
]
```

Forma RFM nativa: `[[{rfm new}, {rfm promising}]]` + `notPurchasedDaysAgo "7"`.

## 2. Em risco de alto valor

Passou do ciclo (1,5 × C < R ≤ 3 × C), já comprou mais de uma vez ou gastou muito. É o segmento que mais merece WhatsApp pessoal. Oferta: teto 15% ou frete + brinde, com prazo.

Nome: `<Loja> | Em risco | alto valor ≥ R$ <M80>`

```json
[
  { "key": "notPurchasedDaysAgo", "operator": "and", "conditions": [{ "operator": "equal", "value": "<1,5C: 90>" }] },
  { "key": "purchasedDaysAgo", "operator": "and", "conditions": [{ "operator": "equal", "value": "<3C: 180>" }] },
  { "key": "totalOrderValue", "operator": "and", "conditions": [{ "operator": "gte", "value": "<M80: 500>" }] }
]
```

Forma RFM nativa (no máximo 2 categorias por audiência; 3 derrubam o backend em qualquer forma. `aboutToSleep` vai em uma segunda audiência ou fica no RFM próprio):

```json
[
  [
    { "key": "rfm", "operator": "and", "conditions": [{ "operator": "equal", "value": "atRisk" }] },
    { "key": "rfm", "operator": "and", "conditions": [{ "operator": "equal", "value": "cantLooseThem" }] }
  ],
  { "key": "totalOrderValue", "operator": "and", "conditions": [{ "operator": "gte", "value": "<M80: 500>" }] }
]
```

Variante "Em risco (todos)": tire o `totalOrderValue`.

## 3. Hibernando

R > 3 × C, com pelo menos um pedido. Uma oferta forte e única; quem não responder vai para o sunset. Oferta: teto 20% uma vez, ou vale em R$.

Nome: `<Loja> | Hibernando | sem compra > <3C>d`

```json
[
  { "key": "totalOrdersCount", "operator": "and", "conditions": [{ "operator": "gte", "value": "1" }] },
  { "key": "notPurchasedDaysAgo", "operator": "and", "conditions": [{ "operator": "equal", "value": "<3C: 180>" }] },
  { "key": "purchasedDaysAgo", "operator": "and", "conditions": [{ "operator": "equal", "value": "730" }] }
]
```

O `purchasedDaysAgo "730"` corta quem não compra há mais de 2 anos (vai direto ao sunset, não à oferta). Forma RFM nativa: `[{rfm hibernating}]`. Variante "Hibernando de alto valor" (`high_value` do dossiê): acrescente `totalOrderValue gte "<M80>"` ou `totalOrdersCount gte "3"`.

## 4. VIP / Campeão

Compra sempre, gasta muito, comprou há pouco. Nunca recebe cupom; recebe acesso antecipado, novidade, pedido de avaliação. Útil também como audiência de **exclusão** de promoções (nó de decisão `audience` no journey-builder).

Nome: `<Loja> | Campeão | F≥3 e ≥ R$ <M80> em <1,5C>d`

```json
[
  { "key": "totalOrdersCount", "operator": "and", "conditions": [{ "operator": "gte", "value": "3" }] },
  { "key": "totalOrderValue", "operator": "and", "conditions": [{ "operator": "gte", "value": "<M80: 500>" }] },
  { "key": "purchasedDaysAgo", "operator": "and", "conditions": [{ "operator": "equal", "value": "<1,5C: 90>" }] }
]
```

Forma RFM nativa: `[[{rfm champion}, {rfm loyal}]]`. Se a loja marca VIP por tag, `customerTag contains "vip"` (confira o slug em `list_customer_tags`).

## 5. Carrinho sem compra

Adicionou ao carrinho e não comprou nos últimos 7 dias. A chave `added_to_cart` não tem janela, então a audiência cresce com o tempo; para recuperação de carrinho em tempo real use o gatilho `cart` da campanha (sem audiência). Esta audiência serve para promoção "você deixou algo" em calendário e para popup onsite.

Nome: `<Loja> | Carrinho | adicionou e não comprou 7d`

```json
[
  { "key": "added_to_cart", "operator": "and", "conditions": [{ "operator": "equal", "value": "true" }] },
  { "key": "notPurchasedDaysAgo", "operator": "and", "conditions": [{ "operator": "equal", "value": "7" }] }
]
```

Mais fundo no funil: troque por `added_shipping_info` ou `added_payment_info` (chegou ao frete / ao pagamento).

## 6. Navegou sem comprar

Viu produto, categoria ou página e não comprou. Sem janela de tempo (a relação `events` está rejeitada): diga isso ao usuário e prefira o recorte por categoria/termo para não falar com a base inteira.

Nome: `<Loja> | Navegou | <categoria ou termo> sem compra 7d`

```json
[
  { "key": "category_viewed", "operator": "and", "conditions": [{ "operator": "contains", "value": "<categoria: vestidos>" }] },
  { "key": "notPurchasedDaysAgo", "operator": "and", "conditions": [{ "operator": "equal", "value": "7" }] }
]
```

Troque `category_viewed` por `product_viewed contains "<nome>"`, `brand_viewed contains "<marca>"` ou `page_viewed contains "/sale"`. Para "navegou e nunca comprou" (lead quente): `neverPurchased "true"` no lugar de `notPurchasedDaysAgo`.

## 7. Comprou categoria X

Base do cross-sell e da reposição. Três formas, da mais precisa para a mais tolerante:

Nome: `<Loja> | Comprou categoria | <X> <N>d`

Com janela (relação `orders` + sub-relação `products`, verificada):

```json
[
  { "type": "relation", "relation": "orders", "quantifier": "some", "filters": [
    { "key": "date", "operator": "and", "conditions": [{ "operator": "inLast", "value": "<N: 90>", "unit": "days" }] },
    { "type": "relation", "relation": "products", "quantifier": "some", "filters": [
      { "key": "productName", "operator": "and", "conditions": [{ "operator": "contains", "value": "<termo: vestido>" }] }
    ] }
  ] },
  { "key": "notPurchasedDaysAgo", "operator": "and", "conditions": [{ "operator": "equal", "value": "7" }] }
]
```

Pela categoria da plataforma (sem janela; 0 se a plataforma não envia categoria): `purchaseProductCategory equal "<X>"`. Por SKU/produto exato: `purchaseProductPlatformId equal "<id>"` ou `purchaseProductSku contains "<prefixo>"`. Reposição no ciclo (ex.: ração a cada 30 dias): relação `orders` com `date inLast "<C>" days` sem o `notPurchasedDaysAgo`, e o journey-builder espera até o dia certo.

## 8. Sunset

Não abre, não clica e não compra há muito tempo. Cada envio para essa lista derruba a entregabilidade de toda a base: um último email e depois reduzir a 1/mês ou parar.

Nome: `<Loja> | Sunset | sem abertura 180d e sem compra 365d`

```json
[
  { "key": "emailNotOpenedDaysAgo", "operator": "and", "conditions": [{ "operator": "equal", "value": "180" }] },
  { "key": "emailNotClickedDaysAgo", "operator": "and", "conditions": [{ "operator": "equal", "value": "180" }] },
  { "key": "notPurchasedDaysAgo", "operator": "and", "conditions": [{ "operator": "equal", "value": "365" }] }
]
```

`emailNotOpenedDaysAgo` inclui quem nunca recebeu email. Para só quem já foi cliente, acrescente `totalOrdersCount gte "1"`; para leads antigos, `neverPurchased "true"` numa audiência separada. Use também como **exclusão** nas promoções.

## 9. Leads (cadastro sem compra)

Boas-vindas e 1ª compra. Sem janela por data de cadastro no catálogo; a jornada de boas-vindas usa `audienceEnrollmentMode: "newMembersOnly"` para pegar só quem entra a partir da ativação.

Nome: `<Loja> | Lead | nunca comprou`

```json
[ { "key": "neverPurchased", "operator": "and", "conditions": [{ "operator": "equal", "value": "true" }] } ]
```

Lead quente: acrescente `added_to_cart "true"` ou `product_viewed contains`.

## 10. Supressão e consentimento (CDP)

O catálogo de `customers` não filtra opt-out, bounce nem reclamação. Consentimento vive no objeto padrão da CDP. Crie como audiências separadas e passe os ids ao journey-builder (nó de decisão `audience` ou escolha de canal).

Nome: `<Loja> | Supressão | sem opt-in email` / `<Loja> | Consentimento | WhatsApp explícito`

```json
{ "source": "custom_object", "customObjectDefinitionId": "standard_customer_object",
  "filters": [ { "type": "field", "apiName": "email_optin", "operator": "equals", "value": false } ] }
```

```json
{ "source": "custom_object", "customObjectDefinitionId": "standard_customer_object",
  "filters": [
    { "type": "field", "apiName": "whatsapp_optin", "operator": "equals", "value": true },
    { "type": "field", "apiName": "whatsapp_optin_source", "operator": "in", "value": ["customer", "emailResubscribe"] }
  ] }
```

`whatsapp_optin_source: "systemDefault"` é opt-in implícito; para WhatsApp promocional prefira origem `customer`. Bounce e reclamação não têm campo na CDP padrão: a plataforma suprime no envio, e o `adstart-campaign-review` lê `message_campaign_events` para auditar.

## 11. Como testar as dez numa chamada

Troque os `<>` pelos valores da loja, monte um objeto `{ nome: filters }` e rode o bloco "Preview em lote" de `references/mcp-workflow.md`. Em loja com pedidos, qualquer `total: 0` nas audiências 1 a 4 e 7 indica filtro errado ou RFM não calculado: isole filtro a filtro antes de criar.
