# Audiências padrão de e-commerce e código do preview

As audiências que quase toda loja precisa, com os filtros exatos no formato de `preview_audience_customers` (source `customers`). Os números de dias usam **C = 60** como exemplo; troque pelo C do dossiê (`rfm.repurchase_cycle_days`) e pelas janelas de 2ª compra (`cohorts.recommended_second_purchase_windows`). Toda audiência promocional carrega a supressão `notPurchasedDaysAgo: "7"` (política de oferta); as demais supressões (descadastro, bounce, reclamação, pedido com problema) não têm filtro no catálogo e ficam na coluna "Supressões" como instrução para a campanha.

## Sumário

1. Código: catálogo, audiências existentes e tags
2. Código: preview em lote
3. Audiências padrão (filtros exatos)
4. RFM nativo (10 categorias)
5. Nomenclatura e colunas da tabela de saída

## 1. Catálogo, audiências existentes e tags

```js
const out = {};
const cat = await tools.call_tool({ capabilityId: "get_audience_filter_catalog", input: { detailLevel: "summary" } });
out.filterKeys = (cat.filters || []).map(f => `${f.section}:${f.key}:${(f.operators || []).join("|")}`);
const a = await tools.call_tool({ capabilityId: "list_audiences", input: {} });
out.audiences = (a.audiences || []).map(x => ({ id: x.id, name: x.name, count: x.customersCount, status: x.aggregationStatus, filters: JSON.stringify(x.filters).slice(0, 300) }));
const t = await tools.call_tool({ capabilityId: "list_customer_tags", input: {} });
out.tags = (t.customerTags || []).map(x => ({ id: x.id, label: x.label, slug: x.slug }));
return out;
```

## 2. Preview em lote

```js
const C = 60;                                    // rfm.repurchase_cycle_days do dossiê
const W = { touch1: 8, lastCall: 45 };           // cohorts.recommended_second_purchase_windows (p25, p75)
const P80 = 900;                                 // percentil 80 de monetary em rfm_per_customer.json
const d = n => String(Math.round(n));
const f = (key, operator, value) => ({ key, operator: "and", conditions: [{ operator, value: String(value) }] });
const between = (key, lo, hi) => ({ key, operator: "and", conditions: [{ operator: "gte", value: String(lo) }, { operator: "lte", value: String(hi) }] });
const rfmOr = (...cats) => { if (cats.length > 2) throw new Error("máximo 2 categorias rfm por filtro: 3+ derruba o backend"); return { key: "rfm", operator: "or", conditions: cats.map(c => ({ operator: "equal", value: c })) }; };
const supress7 = f("notPurchasedDaysAgo", "equal", 7);
const LOJA = "<Nome da loja>";                   // padrão do builder: <Loja> | <Segmento ou gatilho> | <recorte>
const cands = {
  [`${LOJA} | Lead | boas-vindas, nunca comprou`]: [f("neverPurchased", "equal", "true")],
  [`${LOJA} | Novos | 2ª compra, 1 pedido, ${W.touch1} a ${W.lastCall} dias`]: [between("totalOrdersCount", 1, 1), f("purchasedDaysAgo", "equal", W.lastCall), f("notPurchasedDaysAgo", "equal", W.touch1)],
  [`${LOJA} | Fiéis | reposição, 2+ pedidos no ciclo`]: [f("totalOrdersCount", "gte", 2), f("purchasedDaysAgo", "equal", d(1.5 * C)), supress7],
  [`${LOJA} | Em risco | reativação, ${d(1.5 * C)} a ${d(3 * C)} dias`]: [f("notPurchasedDaysAgo", "equal", d(1.5 * C)), f("purchasedDaysAgo", "equal", d(3 * C))],
  [`${LOJA} | Em risco de alto valor | resgate pessoal`]: [f("notPurchasedDaysAgo", "equal", d(1.5 * C)), f("purchasedDaysAgo", "equal", d(3 * C)), [f("totalOrdersCount", "gte", 3), f("totalOrderValue", "gte", P80)]],
  [`${LOJA} | Hibernando | oferta única, +${d(3 * C)} dias`]: [f("notPurchasedDaysAgo", "equal", d(3 * C)), f("hasEcommerceOrder", "equal", "true")],
  [`${LOJA} | Hibernando | sunset, sem compra 365d e sem abrir 180d`]: [f("notPurchasedDaysAgo", "equal", 365), f("emailNotOpenedDaysAgo", "equal", 180)],
  [`${LOJA} | Carrinho | adicionou e não comprou 3d`]: [f("added_to_cart", "equal", "true"), f("notPurchasedDaysAgo", "equal", 3)],
  [`${LOJA} | Checkout | chegou ao pagamento e não comprou 1d`]: [f("added_payment_info", "equal", "true"), f("notPurchasedDaysAgo", "equal", 1)],
  [`${LOJA} | Navegou | viu produto e não comprou 7d`]: [f("product_viewed", "contains", ""), f("notPurchasedDaysAgo", "equal", 7)],
  [`${LOJA} | Campeões | VIP, 3+ pedidos, top 20%, no ciclo`]: [f("totalOrdersCount", "gte", 3), f("totalOrderValue", "gte", P80), f("purchasedDaysAgo", "equal", d(1.5 * C))],
  [`${LOJA} | Campeões | VIP, RFM nativo champion ou cantLooseThem`]: [rfmOr("champion", "cantLooseThem")],
  [`${LOJA} | Aniversariantes | mês, com pedido`]: [f("birthdayMonth", "equal", "true"), f("hasEcommerceOrder", "equal", "true")],
  [`${LOJA} | Comprou <A> | cross-sell, não comprou <B>`]: [f("purchaseProductName", "contains", "<A>"), f("purchaseProductName", "notContains", "<B>"), supress7],
};
const rfmCats = ["champion", "loyal", "potentialloyalist", "new", "promising", "needsAttention", "aboutToSleep", "cantLooseThem", "atRisk", "hibernating"];
const prev = async filters => { try { const r = await tools.call_tool({ capabilityId: "preview_audience_customers", input: { source: "customers", recordsPerPage: 1, filters } }); return { total: r.total }; } catch (e) { return { error: String(e.message || e).slice(0, 160) }; } };
const out = { base: await prev([]), rfm: {}, cands: {} };
for (const c of rfmCats) out.rfm[c] = (await prev([f("rfm", "equal", c)])).total;
for (const [name, filters] of Object.entries(cands)) out.cands[name] = await prev(filters);
return out;
```

Troque `<A>` e `<B>` pelos nomes do par de afinidade do dossiê (`affinity.pairs[].a_name`/`b_name`) ou use `purchaseProductPlatformId` com os ids. Para medir sobreposição entre duas candidatas, faça um preview com os filtros das duas concatenados.

## 3. Audiências padrão

| Audiência | Segmento | Filtros (ver código) | Supressões | Observação |
|---|---|---|---|---|
| Boas-vindas | Lead | `neverPurchased = true` | descadastro | inclui cadastros de popup e app; cruze com `customerTag` (popup) se a loja quiser separar a origem |
| 2ª compra | Novo | 1 pedido exato; comprou nos últimos p75 dias; não comprou nos últimos p25 | comprou há 7 dias (já embutido pelo `notPurchasedDaysAgo` ≥ 7) | janelas do dossiê; se `cohorts` não existir, use 8 e 45 dias e diga que é premissa |
| Reposição no ciclo | Fiel | 2+ pedidos; comprou nos últimos 1,5 × C | comprou há 7 dias | combine com `purchaseProductName` do produto de recompra para a jornada de reposição |
| Reativação | Em risco | não comprou há 1,5 × C; comprou nos últimos 3 × C | pedido com problema (manual) | 2 a 3 toques em 30 dias; teto 15% |
| Resgate pessoal | Em risco de alto valor | Em risco + (3+ pedidos **ou** M ≥ P80) como grupo OR | pedido com problema | poucos clientes, muita receita: WhatsApp pessoal, não disparo |
| Oferta única | Hibernando | não comprou há 3 × C; tem pedido | bounce, reclamação | uma oferta forte (teto 20%), depois sunset |
| Sunset | Hibernando sem engajamento | não comprou há 365 dias; não abriu email há 180 | — | reduzir a 1 envio/mês ou parar; protege a entregabilidade |
| Carrinho abandonado | gatilho | `added_to_cart = true`; não comprou há 3 dias | comprou há 7 dias | o evento não tem janela: serve para o email de retargeting; o gatilho em tempo real é `trigger: cart` no journey-builder |
| Checkout abandonado | gatilho | `added_payment_info = true`; não comprou há 1 dia | — | idem; o mais quente do funil |
| Navegou sem comprar | gatilho | `product_viewed contains ""`; não comprou há 7 dias | — | troque `""` por categoria (`category_viewed`) para peças por categoria |
| VIP | Campeão | 3+ pedidos; M ≥ P80; no ciclo **ou** RFM nativo champion/cantLooseThem | nenhuma promocional | sem cupom; acesso antecipado, brinde, avaliação |
| Aniversário | todos com pedido | `birthdayMonth = true` (+ `hasEcommerceOrder`) | comprou há 7 dias | `birthdayToday` para a jornada diária; depende de data de nascimento no cadastro |
| Cross-sell | Fiel/Novo | comprou A (`contains`/`equal`); não comprou B (`notContains`) | comprou há 7 dias | confira o `notContains` comparando o total com e sem ele; direção pela confiança assimétrica do dossiê |

## 4. RFM nativo

Um preview por categoria (10 chamadas numa execução) com `{ key: "rfm", operator: "and", conditions: [{ operator: "equal", value: "<categoria>" }] }`. Monte a tabela `categoria nativa · total · segmento do plugin correspondente · total do dossiê · diferença` usando a correspondência de `../../shared/rfm-e-segmentos.md`. Divergência acima de 30% em um segmento merece um parágrafo: a regra nativa não é exposta, então a explicação costuma ser (a) clientes não sincronizados, (b) ciclo C diferente do que a plataforma assume, (c) pedidos fora do e-commerce.

## 5. Nomenclatura e tabela de saída

Nome sugerido no padrão do `adstart-audience-builder`: `<Loja> | <Segmento ou gatilho> | <recorte>` (ex.: `Casa Verde | Em risco | reativação, 78 a 156 dias`). Se `list_audiences` mostrar que a casa já usa outro padrão, siga o da casa e diga isso na observação; o que não muda é que o nome carrega o segmento e o recorte em palavras, para que ninguém precise abrir o JSON para saber quem está lá.

Colunas de `audiencias-<slug>.md`: `#` · `Nome sugerido` · `Objetivo / segmento` · `Total (preview)` · `Filtros (JSON)` · `Supressões` · `Observação` · `Próxima skill`. O JSON vai inteiro na célula (uma linha), porque é o que o builder copia para `create_audience`; nada de "filtros parecidos com os de cima".
