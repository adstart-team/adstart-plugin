# Audiências

Quando ler: o usuário quer saber quantos clientes há num recorte ("quantos estão em risco?", "quem eu consigo segmentar?"), quer conferir o RFM nativo, ou pede para criar, montar ou "subir" uma audiência, lista ou público na Adstart.

Filtro largo manda promoção a quem comprou ontem; filtro estreito devolve `customersCount: 0` e a campanha nunca sai. E a plataforma conta diferente do RFM calculado a partir dos pedidos (`analises.md`): só vê clientes cadastrados, tem RFM nativo próprio e filtros com semântica própria. Se a estratégia promete 1.610 Em risco e a audiência tem 400, a campanha nasce errada. Por isso catálogo, preview (total e amostra mostrados ao usuário) e checagem de duplicata vêm antes de qualquer `create_audience`.

- **Dimensionar** ("quantos...?"): só leitura. Nunca cria, mesmo com "já cria" no meio de uma pergunta de tamanho; entregue a tabela e pergunte.
- **Criar** ("cria", "sobe", "pode criar"): só com pedido explícito e depois de o usuário ver total e amostra. Não existe apagar, renomear nem editar audiência pelo MCP: cada `create_audience` é permanente.

## 1. Fluxo

### 1.1 Ciclo, valores e segmentos

1. **Ciclo de recompra C.** Use o C medido numa análise desta conversa (ver `analises.md`) ou o que o usuário disser. Sem isso, o padrão do tipo de operação do `contexto-da-loja` (reposição 45 dias, sazonal ou coleção 90, durável ou ticket alto 180, sem tipo 60) e diga que é premissa.
2. **Janelas em dias inteiros:** Novo = comprou nos últimos round(1,5 × C); Em risco = não comprou nos últimos round(1,5 × C) e comprou nos últimos round(3 × C); Hibernando = não comprou nos últimos round(3 × C).
3. **M80** (valor total comprado que separa o top 20% dos compradores): da análise; sem ela, ache por preview (conte compradores com `hasEcommerceOrder`, depois teste `totalOrderValue gte` em 2 ou 3 valores até chegar perto de 20%) e diga que é aproximado.
4. **Segmentos do usuário.** Se o contexto traz segmentos próprios ("VIP", "Inativos 180+"), valem os nomes e as regras dele: monte o filtro pela regra declarada, devolva declarado × real e nomeie `{Loja} | {nome do usuário} | {recorte}`.
5. **Brief.** Se a audiência é para uma campanha, o brief (ver `calendario-e-ofertas.md`) diz segmento, recorte, supressões e tamanho estimado. Sem brief, pergunte só o que bloqueia: segmento, janela e supressão além das obrigatórias.

### 1.2 Catálogo, audiências existentes e tags

Uma chamada no começo. O catálogo ao vivo manda: se aparecer key nova, ela vale.

```js
const out = {};
for (const section of ["customer", "orders", "events", "engagement"]) {
  const r = await tools.call_tool({ capabilityId: "get_audience_filter_catalog", input: { section, detailLevel: "full" } });
  out[section] = (r.filters || []).map(f => `${f.key}:${(f.operators || []).join("|")}:${f.valueType}`);
}
const a = await tools.call_tool({ capabilityId: "list_audiences", input: {} });
out.audiences = (a.audiences || []).map(x => ({ id: x.id, name: x.name, source: x.source, count: x.customersCount, status: x.aggregationStatus, filters: JSON.stringify(x.filters).slice(0, 300) }));
const t = await tools.call_tool({ capabilityId: "list_customer_tags", input: {} });
out.tags = (t.customerTags || []).map(x => ({ id: x.id, label: x.label, slug: x.slug }));
return out;
```

As existentes evitam duplicar e mostram a nomenclatura da casa. `customerTag` só vale com `label` ou `slug` que exista na lista. `list_audiences` não pagina: projete sempre. Para o contrato completo, `get_audience_filter_catalog` com `section: "overview"` traz `filterContract`.

### 1.3 Montar os `filters`

- `filters` é uma lista de filtros ou grupos: itens do array externo são **AND**; um array interno é um grupo **OR**. Cada filtro é `{ key, operator: "and" | "or", conditions: [{ operator, value }] }`; com uma condition, use `"and"`.
- `value` é **sempre string** (`"30"`, `"true"`, `"2026-05-01T00:00:00.000Z"`). Número cru é rejeitado ("filters: valor inválido").
- Faixa de recência = dois filtros: comprou entre 8 e 45 dias atrás = `purchasedDaysAgo "45"` + `notPurchasedDaysAgo "7"`.
- Contagem exata: `totalOrdersCount` com `gte "1"` e `lte "1"` no mesmo filtro.
- RFM nativo: **no máximo 2 categorias por audiência** (filtro `rfm` com `operator: "or"` e 2 conditions, ou grupo OR com 2). Com 3 ou mais, as duas formas derrubam o backend ("Falha na chamada ao backend"). Para contar Em risco nativo (3 ou 4 categorias), some previews individuais; para criar, use audiências separadas ou a forma por regras.
- Duas condições no **mesmo pedido** (valor ≥ 300 e nos últimos 6 meses; produto X nos últimos 60 dias) pedem a relação `orders` (seção 3).
- Evento + janela de tempo não existe: a relação `events` é rejeitada. Eventos só como filtro simples, sem janela.
- Valor de filtro de evento (categoria, marca, tipo de evento) vem de `list_event_audience_filter_options` (`kind`: `events`, `categories`, `brands`; `search` para achar): nunca digite uma categoria de cabeça, porque valor que não existe devolve 0 em silêncio.
- Antes de propor trocar, substituir ou "consertar" uma audiência existente: `list_message_campaigns_by_audience` mostra quem depende dela. Audiência em campanha ativa não se mexe; cria-se outra e o usuário troca na interface (ou `duplicate_message_campaign` com a nova).
- Não existe "não está na audiência Y". Supressão que o filtro não expressa vira audiência separada (seção 5).
- Não invente key, operador ou valor: se não está no catálogo nem aqui, não use.

### 1.4 Medir

Todos os previews num único `execute` (cada preview é uma ida ao backend; 25 numa chamada custam o mesmo tempo que uma), com erro capturado por candidata, mais a base inteira e as 10 categorias nativas.

```js
const C = 60, M80 = 500, LOJA = "{Loja}";          // premissas: troque pelos da loja
const d = n => String(Math.round(n));
const f = (key, op, v) => ({ key, operator: "and", conditions: [{ operator: op, value: String(v) }] });
const between = (key, lo, hi) => ({ key, operator: "and", conditions: [{ operator: "gte", value: String(lo) }, { operator: "lte", value: String(hi) }] });
const rfmOr = (...c) => { if (c.length > 2) throw new Error("máx. 2 categorias rfm"); return { key: "rfm", operator: "or", conditions: c.map(v => ({ operator: "equal", value: v })) }; };
const cands = {
  [`${LOJA} | Novo | 2ª compra 8-${d(1.5*C)}d`]: [between("totalOrdersCount", 1, 1), f("purchasedDaysAgo", "equal", d(1.5*C)), f("notPurchasedDaysAgo", "equal", 7)],
  [`${LOJA} | Em risco | alto valor ≥ R$ ${M80}`]: [f("notPurchasedDaysAgo", "equal", d(1.5*C)), f("purchasedDaysAgo", "equal", d(3*C)), f("totalOrderValue", "gte", M80)],
  // ... demais candidatas da seção 4
};
const rfmCats = ["champion","loyal","potentialloyalist","new","promising","needsAttention","aboutToSleep","cantLooseThem","atRisk","hibernating"];
const prev = async (filters, n = 1) => { try { const r = await tools.call_tool({ capabilityId: "preview_audience_customers", input: { source: "customers", recordsPerPage: n, filters } });
  return { total: r.total, sample: (r.customers || []).map(c => ({ n: c.fullName, o: c.ordersAmount, ltv: c.ltv, rfm: c.rfmCategory, tags: c.customerTags })) };
} catch (e) { return { error: String(e.message || e).slice(0, 160) }; } };
const out = { base: (await prev([])).total, compradores: (await prev([f("hasEcommerceOrder", "equal", "true")])).total, rfm: {}, cands: {} };
try { const a = (await tools.call_tool({ capabilityId: "get_latest_rfm_analysis", input: {} })).latestDailyRfmAnalysis;   // uma chamada, com as faixas
  out.rfm = { data: a.date, faixas: Object.fromEntries(Object.entries(a.analysisCategories || {}).map(([k, v]) => [k, { n: v.count, ultimaCompra: v.recency, pedidos: v.frequency, valor: v.monetary }])) };
} catch (e) { for (const c of rfmCats) out.rfm[c] = (await prev([f("rfm", "equal", c)])).total; }   // sem análise: contagem pelo filtro
for (const [name, filters] of Object.entries(cands)) out.cands[name] = await prev(filters, 5);
return out;
```

Filtro com "valor inválido": corrija a forma pela seção 2 e rode de novo só aquele; a linha não some da tabela. `total: 0` em loja com pedidos: isole filtro a filtro.

```js
const filters = [ /* os da audiência que zerou */ ];
const out = {};
for (let i = 0; i < filters.length; i++) { const x = filters[i]; const k = Array.isArray(x) ? `grupo${i}` : (x.key || x.relation);
  try { out[k] = (await tools.call_tool({ capabilityId: "preview_audience_customers", input: { filters: [x], recordsPerPage: 1 } })).total; }
  catch (e) { out[k] = "erro: " + String(e.message || e).slice(0, 120); } }
return out;
```

Leitura: `get_latest_rfm_analysis` "não encontrado" ou `rfm` zerado em todas as categorias = a plataforma não calculou RFM (use a forma por regras). As chaves da análise (`potentialLoyalist`, `needAttention`, `cantLoose`) **não** servem de valor de filtro: no filtro, use `rfmCats`; `purchaseProductCategory` zerado = a integração não manda categoria (use `purchaseProductName` ou a relação `orders` + `products`).

### 1.5 Interpretar

- **Base na plataforma × compradores da análise.** Muito menos clientes na Adstart do que nos pedidos = clientes não sincronizados (ou vivendo só na CDP). Nenhuma audiência alcança quem não está lá. Diferença acima de 50%: pare e peça confirmação de que a integração de clientes está ativa antes de dimensionar o resto.
- **RFM nativo × segmento calculado.** As faixas de `get_latest_rfm_analysis` mostram a regra nativa desta loja (última compra entre tais datas, tantos pedidos, tal valor): compare com o ciclo C antes de escolher entre audiência por RFM nativo ou por regras. Correspondência aproximada: Campeão ≈ `champion`, `cantLooseThem` quando ainda recente; Fiel ≈ `loyal`, `potentialloyalist`; Novo ≈ `new`, `promising`; Em risco ≈ `needsAttention`, `aboutToSleep`, `atRisk`, `cantLooseThem`; Hibernando ≈ `hibernating`. Para o tamanho vale o preview; para a estratégia, a análise. Divergência acima de 30% num segmento merece explicação: clientes não sincronizados, ciclo diferente do que a plataforma assume, pedidos fora do e-commerce.
- **Tamanho.** Abaixo de 50 clientes, uma audiência promocional não paga o esforço: junte com a vizinha ou alargue a janela. Acima de 40% da base numa única audiência promocional, estreite. Muito acima do estimado no brief: faltou supressão ou a janela está larga.
- **Sobreposição.** Duas campanhas na mesma semana para audiências que se cruzam violam o intervalo de 7 dias entre promoções. Meça a interseção com um preview dos filtros das duas concatenados e proponha a exclusão.
- **Alcance.** O preview conta clientes, não contatáveis. Quem tem email ou telefone decide a jornada (`hasCustomerEmail`, ver `jornadas.md`). Os totais são tetos.

### 1.6 Duplicata e nome

```js
const norm = v => Array.isArray(v) ? v.map(norm) : (v && typeof v === "object") ? Object.fromEntries(Object.keys(v).sort().map(k => [k, norm(v[k])])) : v;
const target = JSON.stringify(norm([ /* filters planejados */ ]));
const a = await tools.call_tool({ capabilityId: "list_audiences", input: {} });
const all = (a.audiences || []).map(x => ({ id: x.id, name: x.name, count: x.customersCount, status: x.aggregationStatus, filters: x.filters }));
return { same: all.filter(x => JSON.stringify(norm(x.filters)) === target).map(({ filters, ...r }) => r),
         similar: all.filter(x => /Em risco|atRisk/i.test(x.name)).map(({ filters, ...r }) => r) }; // ajuste o termo
```

Filtros iguais (ou mesmo nome e recorte): reaproveite o id e diga; duas audiências iguais com nomes diferentes viram duas campanhas para a mesma base. Recorte mudou: crie a nova com o recorte no nome e avise que a antiga continua existindo.

Nome: `{Loja} | {Segmento ou gatilho} | {recorte}`, com janela e valor no recorte, para o nome continuar verdadeiro quando a loja tiver 40 audiências. Exemplos: `{Loja} | Novo | 2ª compra 8-90d`, `{Loja} | Em risco | alto valor ≥ R$ 500`, `{Loja} | Comprou categoria | {Categoria} 90d`, `{Loja} | Supressão | sem opt-in email`. Se a casa já usa outro padrão (visto em `list_audiences`) ou a carteira define um (ver `carteira.md`), siga o da casa; o que não muda é o nome carregar segmento e recorte em palavras.

### 1.7 Criar e acompanhar (action, só com pedido explícito)

```js
const planned = { "{Loja} | Em risco | alto valor ≥ R$ 500": [ /* filters do preview aprovado */ ] };
const out = {};
for (const [name, filters] of Object.entries(planned)) {
  try { const r = await tools.call_tool({ capabilityId: "create_audience", input: { name, filters } });
    const g = await tools.call_tool({ capabilityId: "get_audience", input: { audienceId: r.audienceId } }); const x = g.audience || g;
    out[name] = { audienceId: r.audienceId, status: x.aggregationStatus, count: x.customersCount, processed: x.aggregationProcessedCount, total: x.aggregationTotalCount };
  } catch (e) { out[name] = { error: String(e.message || e).slice(0, 200) }; }
}
return out;
```

Na CDP, acrescente `source: "custom_object"` e `customObjectDefinitionId`. A agregação é assíncrona: consulte `get_audience` de novo até `aggregationStatus: "READY"` (não crie outra). Se o `customersCount` final divergir do preview, diga. Se o `execute` cair com `BACKEND_UNAVAILABLE`, rode `list_audiences` filtrando pelo nome antes de repetir: a criação pode ter concluído. Não crie campanha aqui (ver `jornadas.md`).

### 1.8 Entregar

Dimensionamento: cabeçalho com loja, data, C e origem (medido, declarado ou premissa), base na plataforma, compradores, e a tabela do RFM nativo (categoria · total · segmento correspondente · total da análise · diferença). Depois:

| # | Nome sugerido | Objetivo / segmento | Total (preview) | Filtros (JSON) | Supressões | Observação |
|---|---|---|---|---|---|---|
| 3 | {Loja} \| Em risco \| reativação 78-156d | reativar antes de hibernar / Em risco | 1.238 | JSON inteiro numa linha | pedido com problema (manual); bounce e reclamação na campanha | análise: 1.610 (−23%: clientes sem cadastro); nativo atRisk + aboutToSleep + needsAttention = 1.402 |

O JSON vai inteiro na célula, porque é o que se copia para `create_audience`; nada de "filtros parecidos com os de cima". A observação carrega a divergência com número e causa provável. No chat, destaque as 5 audiências mais valiosas e as pendências (tag inexistente, status bruto a confirmar, divergência grande). Lista longa: ofereça como arquivo.

Criação:

```markdown
## Audiências criadas: {Loja} (02/12/2026)
| Audiência | id | Filtros (resumo) | Preview | customersCount | Obs. |
| {Loja} | Em risco | alto valor ≥ R$ 500 | aud_xxx | sem compra 90-180d, total ≥ 500 | 412 | 412 (READY) | — |
| {Loja} | Supressão | sem opt-in email | aud_yyy | CDP email_optin = false | 1.208 | 1.208 | usar no nó audience |
Premissas: C = 60 dias (padrão); M80 = R$ 500 (aproximado por preview). Reaproveitadas: nome / id.
Não criadas: nome (preview 0; motivo). Pendências: evento sem janela; status bruto a confirmar.
Próximo passo: montar a campanha com esses ids (jornadas.md).
```

Audiência errada fica na conta: diga o nome para o usuário apagar na interface.

## 2. Catálogo de filtros (source `customers`)

| Seção | key | Operadores | Valor e uso |
|---|---|---|---|
| customer | `rfm` | `equal` | `champion`, `loyal`, `potentialloyalist`, `new`, `promising`, `needsAttention`, `aboutToSleep`, `cantLooseThem`, `atRisk`, `hibernating` |
| customer | `customerTag` | `equal`, `contains`, `notContains`, `startsWith`, `endsWith` | label ou slug real |
| customer | `gender` | `equal`, `notEqual` | `male`, `female`, `unknown` (em geral a maioria) |
| customer | `documentType` | `equal`, `notEqual` | `cpf`, `cnpj`, `unknown`: separa B2B |
| customer | `customerCity` | `equal`, `notEqual` | ignora caixa, preserva acento |
| customer | `customerState` | `equal`, `notEqual`, `contains`... | UF; várias = `operator: "or"` |
| customer | `hasAppInstalled` | `equal` | só `"true"`: audiência de push |
| customer | `birthdayToday` / `birthdayMonth` | `equal` | `"true"`; depende de data de nascimento |
| orders | `purchaseDate` / `lastPurchaseDate` / `notPurchasedDate` | `gte`, `lte` | ISO UTC com `Z` |
| orders | `neverPurchased` | `equal` | `"true"`: cadastro sem pedido |
| orders | `hasEcommerceOrder` / `hasMarketplaceOrder` | `equal` | `"true"` (marketplace raramente tem email útil) |
| orders | `orderPlatformStatus` / `orderPaymentMethodName` | `equal` | valor **bruto** da plataforma ("Entregue", "Pix") |
| orders | `purchasedDaysAgo` | `equal` | comprou nos últimos N dias |
| orders | `notPurchasedDaysAgo` | `equal` | não comprou nos últimos N; também a supressão de 7 dias |
| orders | `averageTicket` / `totalOrderValue` / `totalOrdersCount` | `gte`, `lte` | ticket, M, F (número em string) |
| orders | `purchaseProductSku` / `Name` / `PlatformSkuId` / `PlatformId` | `equal`, `contains`, `notContains`... | comprou produto, sem janela; id é mais preciso que nome |
| orders | `purchaseProductCategory` | `equal` | 0 se a integração não manda categoria |
| events | `page_viewed`, `product_viewed`, `category_viewed`, `brand_viewed` | `equal`, `notEqual`, `contains` | trecho; `product_viewed contains ""` casa qualquer visualização |
| events | `view_cart`, `added_to_cart`, `removed_from_cart`, `added_shipping_info`, `added_payment_info`, `purchase` | `equal` | `"true"` |
| events | `payment_method_selected` | `equal` | ex.: `pix` |
| engagement | `emailOpenedDaysAgo`, `emailClickedDaysAgo`, `emailNotOpenedDaysAgo`, `emailNotClickedDaysAgo` | `equal` | N em string |

Eventos não têm janela ("adicionou ao carrinho" pode ter sido há um ano): combine com recência de compra e avise; dependem de o rastreamento da loja capturar o evento. `emailNotOpenedDaysAgo` inclui quem nunca recebeu email. Limites: 15 itens por grupo, profundidade 2, uma relação `products` por relação `orders`, janela de até 3650 dias.

## 3. Relação `orders` e audiências da CDP

Relação `orders`: campos do pedido `status` (normalizado), `origin` (`ecommerce`), `platformStatus` (bruto), `paymentMethodName`, `paidAmount`, `itemsCount`, `date` (`inLast` com `unit` em `minutes`, `hours`, `days`, `months`). Campos de produto (`productName`, `skuName`, `platformProductId`, `platformSkuId`, `quantity`, `paidPrice`) **só na sub-relação `products`**; direto em `orders` é rejeitado. `status` com `operator: "or"` e várias conditions passa.

```json
{ "type": "relation", "relation": "orders", "quantifier": "some", "filters": [
  { "key": "date", "operator": "and", "conditions": [{ "operator": "inLast", "value": "90", "unit": "days" }] },
  { "type": "relation", "relation": "products", "quantifier": "some", "filters": [
    { "key": "productName", "operator": "and", "conditions": [{ "operator": "contains", "value": "{termo}" }] } ] } ] }
```

CDP (`source: "custom_object"`): `list_custom_object_audience_sources` lista os objetos ativos; `sources[].id` é o `customObjectDefinitionId` e `fields[].fieldApiName` as `apiName` válidas (com `scalarFieldType` e `enumOptions`). Filtros `{ type: "field", apiName, operator: equals | contains | gte | lte | in, value }`, com `value` no tipo do campo (`true`, `2`, lista com `in`, ISO em datas); array interno = OR. O preview devolve `records[].values` e traz email e telefone.

```js
const s = await tools.call_tool({ capabilityId: "list_custom_object_audience_sources", input: {} });
const sources = (s.sources || []).map(x => ({ id: x.id, apiName: x.objectApiName, label: x.objectLabel, fields: (x.fields || []).map(f => `${f.fieldApiName}:${f.scalarFieldType}:${(f.enumOptions || []).map(o => o.optionApiName).join("|")}`) }));
const p = await tools.call_tool({ capabilityId: "preview_audience_customers", input: { source: "custom_object", customObjectDefinitionId: "standard_customer_object", filters: [{ type: "field", apiName: "email_optin", operator: "equals", value: false }], recordsPerPage: 3 } });
return { sources, total: p.total };
```

`standard_customer_object` tem `email_optin`, `whatsapp_optin`, `sms_optin`, `app_push_optin`, `*_optin_source` (`systemDefault`, `emailUnsubscribe`, `emailResubscribe`, `emailBusiness`, `customer`, `business`), `*_optin_occurred_at`, `rfm_category_label`, `ltv`, `orders_amount`, `first_ordered_at`, `email`, `phone`, `gender`, `date_of_birth`. `rfm_category_label` tem **grafia diferente** do filtro `rfm`: `potentialLoyalist`, `needAttention`, `cantLoose`. Não copie valores de um para o outro.

Objetos do nicho (pet, criança, perfil): mesma forma, com o id do objeto e o campo (ex.: `pet.porte equals grande`); entram como candidatas quando o campo tem preenchimento acima de 30%. Nome `{Loja} | {entidade: recorte} | {canal}`. A plataforma projeta os clientes relacionados, mas filtro por relacionamento não é documentado: confirme no preview que a audiência devolve os responsáveis antes de prometer. Objeto que não aparece nas fontes precisa ser habilitado na interface. Modelo de dados em `catalogo-e-cdp.md`.

## 4. Audiências padrão de e-commerce

Valores de exemplo com C = 60 e M80 = 500. Toda audiência promocional leva `notPurchasedDaysAgo "7"`; jornadas pós-compra e transacionais não. Ofertas por segmento em `calendario-e-ofertas.md`. Abreviação: `f(key, op, valor)` = `{ "key", "operator": "and", "conditions": [{ "operator", "value" }] }`.

| # | Audiência e nome | Filtros (regras) | Forma RFM nativa | Notas |
|---|---|---|---|---|
| 0 | Status de pedido: `Loja \| Status \| {status}` | relação `orders` com `status equal {valor}` + `date inLast 2 days` | — | uma por status (aguardando pagamento, aprovado, despachado, entregue, cancelado) para as campanhas de status (`jornadas.md`, grafo 0). Aqui o `status` é o normalizado da Adstart, em minúsculas: `approved` e `canceled` confirmados por preview; os da exportação de pedidos (`PAYMENT_APPROVED`, `INVOICED`, `DELIVERED`) devolvem 0 neste filtro. Outros valores (`pending`, `delivered`, `invoiced`) dependem da integração: confirme cada um com preview, porque valor errado devolve 0 em silêncio. `platformStatus` quando a loja precisa do texto bruto ("saiu para entrega"). Sem oferta |
| 1 | Lead: `Loja \| Lead \| nunca comprou` | `f(neverPurchased, equal, "true")` | — | sem janela por cadastro: a jornada usa `newMembersOnly`. Lead quente: + `added_to_cart` ou `product_viewed contains` |
| 2 | 2ª compra: `Loja \| Novo \| 2ª compra 8-90d` | `totalOrdersCount` 1..1; `purchasedDaysAgo "90"` (1,5C); `notPurchasedDaysAgo "7"` | grupo `rfm` `new` + `promising` e `notPurchasedDaysAgo "7"` | com janelas de 2ª compra medidas (p25 e p75 dos dias até a 2ª compra), use `notPurchasedDaysAgo` p25 e `purchasedDaysAgo` p75. Teto 10% ou frete |
| 3 | Fiel, reposição: `Loja \| Fiel \| 2+ pedidos no ciclo` | `totalOrdersCount gte "2"`; `purchasedDaysAgo "90"`; supressão 7 | `loyal` + `potentialloyalist` | some `purchaseProductName` do item de reposição |
| 4 | Em risco (todos): `Loja \| Em risco \| 90-180d` | `notPurchasedDaysAgo "90"`; `purchasedDaysAgo "180"` | `atRisk` + `cantLooseThem` numa; `needsAttention` + `aboutToSleep` em outra | 2 a 3 toques em 30 dias; teto 15% com prazo |
| 5 | Em risco de alto valor: `Loja \| Em risco \| alto valor ≥ R$ 500` | os dois de cima + `totalOrderValue gte "500"`, ou grupo OR `[totalOrdersCount gte "3", totalOrderValue gte "500"]` | grupo `atRisk` + `cantLooseThem` e `totalOrderValue gte "500"` | poucos clientes, muita receita: WhatsApp pessoal, não disparo |
| 6 | Hibernando: `Loja \| Hibernando \| sem compra 180-730d` | `totalOrdersCount gte "1"`; `notPurchasedDaysAgo "180"`; `purchasedDaysAgo "730"` | `hibernating` | os 730 dias mandam quem sumiu há mais de 2 anos direto ao sunset. Uma oferta forte (teto 20%), depois sunset. Alto valor: + `totalOrderValue gte` M80 |
| 7 | VIP: `Loja \| Campeão \| F≥3 e ≥ R$ 500 em 90d` | `totalOrdersCount gte "3"`; `totalOrderValue gte "500"`; `purchasedDaysAgo "90"` | `champion` + `loyal` | sem cupom: acesso antecipado, brinde, avaliação. Também serve de exclusão em promoções. VIP por tag: `customerTag contains` com slug real |
| 8 | Carrinho: `Loja \| Carrinho \| adicionou e não comprou 7d` | `f(added_to_cart, equal, "true")`; `notPurchasedDaysAgo "7"` | — | cresce com o tempo (sem janela). Serve a promoção de calendário e popup; recuperação em tempo real é o gatilho `cart` (`jornadas.md`). Mais fundo: `added_shipping_info`, `added_payment_info` com `notPurchasedDaysAgo "1"` |
| 9 | Navegou: `Loja \| Navegou \| {categoria} sem compra 7d` | `category_viewed contains "{categoria}"`; `notPurchasedDaysAgo "7"` | — | prefira recorte por categoria, produto, marca ou `page_viewed contains "/sale"` a `product_viewed contains ""` (base inteira de quem navegou). Nunca comprou: `neverPurchased` no lugar da recência |
| 10 | Comprou X: `Loja \| Comprou categoria \| {X} 90d` | relação `orders` + `date inLast 90 days` + `products` (seção 3); supressão 7 | — | sem janela: `purchaseProductCategory equal` ou `purchaseProductPlatformId equal`. Reposição: `date inLast` C, sem a supressão, e a jornada espera o dia certo |
| 11 | Cross-sell: `Loja \| Comprou A \| não comprou B` | `purchaseProductName contains "A"`; `purchaseProductName notContains "B"`; supressão 7 | — | confira o `notContains` comparando o total com e sem ele; direção pelo par de afinidade (`catalogo-e-cdp.md`) |
| 12 | Sunset: `Loja \| Sunset \| sem abertura 180d e sem compra 365d` | `emailNotOpenedDaysAgo "180"`; `emailNotClickedDaysAgo "180"`; `notPurchasedDaysAgo "365"` | — | só ex-clientes: + `totalOrdersCount gte "1"`; leads antigos em outra com `neverPurchased`. Um último email, depois 1 por mês ou parar. Também exclusão em promoções |
| 13 | Aniversário: `Loja \| Aniversariantes \| mês, com pedido` | `birthdayMonth "true"`; `hasEcommerceOrder "true"`; supressão 7 | — | `birthdayToday` para a jornada diária |
| 14 | Consentimento (CDP): `Loja \| Supressão \| sem opt-in email`; `Loja \| Consentimento \| WhatsApp explícito` | `email_optin equals false`; `whatsapp_optin equals true` + `whatsapp_optin_source in ["customer","emailResubscribe"]` | — | `systemDefault` é opt-in implícito: para WhatsApp promocional prefira origem `customer` |

Outros recortes da seção `customer`: UF (`customerState` com `or`), B2B (`documentType cnpj`), push (`hasAppInstalled`).

Em loja com pedidos, `total: 0` nas audiências 2 a 7 e 10 indica filtro errado ou RFM não calculado. Em loja sem pedidos tudo de compra e RFM volta 0; só `neverPurchased`, engajamento e CDP contam, e a tabela vira relatório de prontidão.

## 5. Supressões

Obrigatórias em toda promoção: comprou nos últimos 7 dias, pedido com problema aberto, descadastrado, bounce, reclamação.

- **Comprou nos últimos 7 dias:** no próprio filtro (`notPurchasedDaysAgo "7"`).
- **Pedido com problema:** só por `orderPlatformStatus` com o valor bruto da loja. Sem a lista de status, fica como pendência manual.
- **Sem opt-in:** audiência separada da CDP (item 14), usada num nó de decisão `audience` da campanha ou na escolha de canal (`jornadas.md`).
- **Bounce e reclamação:** não têm filtro nem campo na CDP padrão. A plataforma suprime no envio; anote "aplicar na campanha" e audite pelos eventos de campanha (ver `analises.md`).
- **Campeões em promoção com cupom:** fora da audiência ou excluídos pela audiência VIP.

## 6. Armadilhas verificadas

- Relação `events` rejeitada em todas as variações, inclusive o exemplo "Busca por termo" do próprio catálogo: sem filtro de evento por janela nem por termo de busca. Vale retestar de tempos em tempos com o exemplo do catálogo.
- `rfm` com valor fora da lista (ex.: `"vip"`) não dá erro e devolve 0. Total 0 pode ser grafia: confira contra as 10 categorias.
- Dentro da relação `orders`, `status` usa valor normalizado; o filtro simples `orderPlatformStatus` usa o bruto.
- A amostra do preview (`source: customers`) traz `id`, `fullName`, `ordersAmount`, `ltv`, `ecommerceApprovedLtv`, `rfmCategory` (pode vir `null`) e `customerTags`, sem email nem telefone. `recordsPerPage` de 1 a 20, `page` começa em 0.
- `get_audience` e `list_audiences` devolvem `id`, `name`, `source`, `customObjectDefinitionId`, `filters`, `customersCount`, `aggregationStatus`, `aggregationTotalCount`, `aggregationProcessedCount`; `create_audience` devolve `audienceId`.

| Sintoma | Causa provável | Correção |
|---|---|---|
| "filters: valor inválido" antes de executar | número cru; relação `events`; campo de produto direto em `orders` | string; filtro simples de evento; sub-relação `products` |
| "Falha na chamada ao backend" | 3+ categorias `rfm` | até 2; audiências separadas ou regras |
| `total: 0` em tudo | loja sem pedidos ou RFM não calculado | isolar filtro a filtro; forma por regras |
| `customersCount` menor que o preview | agregação em andamento | `get_audience` até `READY` |
| Audiência criada duas vezes | `execute` repetido após timeout | `list_audiences` pelo nome antes de repetir |

## 7. Quando parar e perguntar

- Dado que o catálogo não tem (margem, categoria sem integração, consentimento de WhatsApp fora da CDP): diga o filtro que mais se aproxima e o que fica para a campanha ou para a CDP.
- Tag citada ("VIP") que não existe em `list_customer_tags`: pergunte se é para usar a regra por valor ou criar a tag na interface.
- Base na plataforma 50% menor que os compradores da análise: confirme a integração antes de seguir.
- Pedido de "cria" sem preview visto pelo usuário: mostre total e amostra e peça o "pode criar".
