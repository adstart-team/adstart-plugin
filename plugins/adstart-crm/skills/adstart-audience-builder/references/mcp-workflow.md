# Fluxo no MCP: audiências

Todas as chamadas passam por `execute` do MCP da Adstart (Code Mode) com o `businessId` da loja escolhida. Dentro do código, `await tools.call_tool({ capabilityId, input })` e `return` só do que vai ler. Nunca invente ids: `audienceId`, `customObjectDefinitionId` e ids de tag vêm sempre de uma chamada anterior. Só a seção 6 executa uma action.

## Sumário

1. Catálogo projetado
2. Preview em lote
3. Isolar o filtro que zera
4. Contagem por categoria RFM nativa
5. Duplicata
6. Criar e acompanhar (action)
7. Audiência da CDP
8. Escrever o id no brief
9. Erros comuns

## 1. Catálogo projetado

A resposta `full` de todas as seções tem dezenas de KB. Leia por seção e projete.

```js
const out = {};
for (const section of ["customer", "orders", "events", "engagement"]) {
  const r = await tools.call_tool({ capabilityId: "get_audience_filter_catalog", input: { section, detailLevel: "full" } });
  out[section] = (r.filters || []).map(f => ({ key: f.key, valueType: f.valueType, operators: f.operators, notes: f.notes, example: f.examples?.[0] }));
}
const ov = await tools.call_tool({ capabilityId: "get_audience_filter_catalog", input: { section: "overview", detailLevel: "full" } });
out.contract = ov.filterContract;
return out;
```

Tags, quando a audiência usa `customerTag`:

```js
const t = await tools.call_tool({ capabilityId: "list_customer_tags", input: {} });
return (t.customerTags || []).map(x => ({ id: x.id, label: x.label, slug: x.slug }));
```

## 2. Preview em lote

Uma chamada para todas as audiências do pedido. Erros ficam no resultado em vez de derrubar o lote.

```js
const C = 60, M80 = 500; // do dossiê; sem dossiê, premissa
const d = n => String(n);
const planned = {
  "Casa Verde | Novo | 2ª compra 8-90d": [
    { key: "totalOrdersCount", operator: "and", conditions: [{ operator: "gte", value: "1" }, { operator: "lte", value: "1" }] },
    { key: "purchasedDaysAgo", operator: "and", conditions: [{ operator: "equal", value: d(1.5 * C) }] },
    { key: "notPurchasedDaysAgo", operator: "and", conditions: [{ operator: "equal", value: "7" }] },
  ],
  "Casa Verde | Em risco | alto valor ≥ R$ 500": [
    { key: "notPurchasedDaysAgo", operator: "and", conditions: [{ operator: "equal", value: d(1.5 * C) }] },
    { key: "purchasedDaysAgo", operator: "and", conditions: [{ operator: "equal", value: d(3 * C) }] },
    { key: "totalOrderValue", operator: "and", conditions: [{ operator: "gte", value: d(M80) }] },
  ],
};
const out = {};
for (const [name, filters] of Object.entries(planned)) {
  try {
    const r = await tools.call_tool({ capabilityId: "preview_audience_customers", input: { filters, recordsPerPage: 5 } });
    out[name] = { total: r.total, sample: (r.customers || []).map(c => ({ name: c.fullName, orders: c.ordersAmount, ltv: c.ltv, rfm: c.rfmCategory, tags: c.customerTags })) };
  } catch (e) { out[name] = { error: String(e.message || e).slice(0, 200) }; }
}
return out;
```

Mostre a tabela ao usuário (nome, filtros em uma linha, total, estimado do brief, observação) antes de criar.

## 3. Isolar o filtro que zera

Quando um preview volta 0 em loja com pedidos, rode cada filtro sozinho para saber qual corta tudo.

```js
const filters = [ /* os filtros da audiência que zerou */ ];
const out = {};
for (let i = 0; i < filters.length; i++) {
  const f = filters[i];
  const label = Array.isArray(f) ? `grupo${i}` : (f.key || f.relation);
  try { const r = await tools.call_tool({ capabilityId: "preview_audience_customers", input: { filters: [f], recordsPerPage: 1 } }); out[label] = r.total; }
  catch (e) { out[label] = "erro: " + String(e.message || e).slice(0, 120); }
}
return out;
```

Leitura: `rfm` zerado em todos os valores = a plataforma não calculou RFM para a loja (use a forma por regras); `purchaseProductCategory` zerado = a plataforma não envia categoria (use `purchaseProductName` ou a relação `orders` + `products`); relação `events` com erro = limitação conhecida.

## 4. Contagem por categoria RFM nativa

Para comparar com o dossiê (uma chamada, dez previews):

```js
const cats = ["champion","loyal","potentialloyalist","new","promising","needsAttention","aboutToSleep","cantLooseThem","atRisk","hibernating"];
const out = {};
for (const c of cats) { const r = await tools.call_tool({ capabilityId: "preview_audience_customers", input: { filters: [{ key: "rfm", operator: "and", conditions: [{ operator: "equal", value: c }] }], recordsPerPage: 1 } }); out[c] = r.total; }
return out;
```

## 5. Duplicata

```js
// normaliza a ordem das chaves para comparar filters de origens diferentes
const norm = v => Array.isArray(v) ? v.map(norm) : (v && typeof v === "object") ? Object.fromEntries(Object.keys(v).sort().map(k => [k, norm(v[k])])) : v;
const target = JSON.stringify(norm([ /* filters planejados */ ]));
const a = await tools.call_tool({ capabilityId: "list_audiences", input: {} });
const all = (a.audiences || []).map(x => ({ id: x.id, name: x.name, source: x.source, count: x.customersCount, status: x.aggregationStatus, filters: x.filters }));
const same = all.filter(x => JSON.stringify(norm(x.filters)) === target);
const similar = all.filter(x => /Em risco|atRisk/i.test(x.name)); // ajuste ao segmento
return { total: all.length, same, similar: similar.map(({ filters, ...r }) => r) };
```

Se `same` vier vazio mas uma `similar` tiver o mesmo nome e recorte, abra os `filters` dela e compare à mão (valores em string, janelas). Reaproveite o id quando for igual; se o recorte mudou (outra janela), crie a nova com o recorte no nome e avise que a antiga continua existindo (não há capability para apagar audiência).

## 6. Criar e acompanhar (action: só com pedido explícito)

```js
const res = await tools.call_tool({ capabilityId: "create_audience", input: {
  name: "Casa Verde | Em risco | alto valor ≥ R$ 500",
  filters: [ /* os mesmos filters do preview aprovado */ ]
} });
const g = await tools.call_tool({ capabilityId: "get_audience", input: { audienceId: res.audienceId } });
const a = g.audience || g;
return { audienceId: res.audienceId, status: a.aggregationStatus, count: a.customersCount, processed: a.aggregationProcessedCount, total: a.aggregationTotalCount };
```

Se `aggregationStatus` ainda não for `READY`, consulte de novo com `get_audience` depois de alguns segundos (não crie outra). Para várias audiências, crie todas num `execute` e devolva `{ nome: { audienceId, count } }`. Se o `execute` falhar no meio com `BACKEND_UNAVAILABLE`, antes de repetir rode `list_audiences` filtrando pelo `name`: a criação pode ter concluído.

## 7. Audiência da CDP

```js
const s = await tools.call_tool({ capabilityId: "list_custom_object_audience_sources", input: {} });
const sources = (s.sources || []).map(x => ({ id: x.id, apiName: x.objectApiName, label: x.objectLabel, fields: (x.fields || []).map(f => ({ apiName: f.fieldApiName, type: f.scalarFieldType, options: (f.enumOptions || []).map(o => o.optionApiName) })) }));
const std = sources.find(x => x.id === "standard_customer_object");
const prev = await tools.call_tool({ capabilityId: "preview_audience_customers", input: {
  source: "custom_object", customObjectDefinitionId: "standard_customer_object",
  filters: [{ type: "field", apiName: "email_optin", operator: "equals", value: false }], recordsPerPage: 3
} });
return { sources: sources.map(({ fields, ...r }) => r), stdFields: std?.fields, total: prev.total, sample: (prev.records || []).map(r => r.values?.full_name) };
```

Criação: `create_audience` com `source: "custom_object"`, `customObjectDefinitionId` e os mesmos `filters`.

## 8. Escrever o id no brief

Edite a seção "Segmento e audiência" do `brief-<slug>-<campanha>.md`:

```markdown
- Audiência na Adstart: Casa Verde | Em risco | alto valor ≥ R$ 500 / aud_xxx · tamanho real: 412 (16/10/2026)
- Supressões em audiência separada: Casa Verde | Supressão | sem opt-in email / aud_yyy (nó de decisão `audience` no journey-builder)
- Premissas: C = 60 dias (padrão); M80 = R$ 500 (dossiê seção 4)
```

## 9. Erros comuns

| Sintoma | Causa provável | Correção |
|---|---|---|
| `filters: valor inválido` antes de executar | número cru em `value`; relação `events`; campo de produto direto na relação `orders` | `value` em string; chaves simples de evento; sub-relação `products` |
| `Falha na chamada ao backend` | 3 ou mais categorias `rfm` na mesma audiência (qualquer forma) | no máximo 2 categorias; audiências separadas ou RFM próprio |
| `total: 0` em tudo | conta sem pedidos ou RFM não calculado | isole filtro a filtro (seção 3); use a forma por regras |
| `customersCount` menor que o `total` do preview | agregação em andamento | `get_audience` até `READY` |
| Audiência criada duas vezes | `execute` repetido após timeout | `list_audiences` pelo `name` antes de repetir |
