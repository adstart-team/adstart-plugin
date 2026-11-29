---
name: adstart-audience-builder
description: 'Cria na Adstart, pelo MCP, as audiências que a estratégia e o calendário de CRM planejaram - monta os `filters` pelo catálogo (`get_audience_filter_catalog`, inclusive a categoria RFM nativa), valida tamanho e amostra com `preview_audience_customers`, evita duplicata com `list_audiences`, nomeia no padrão `Loja | Segmento ou gatilho | recorte`, cria com `create_audience`, acompanha `customersCount` com `get_audience` e escreve o id de volta no brief da campanha. Use sempre que o usuário pedir para criar, montar, gerar ou "subir" uma audiência, segmento, lista, público ou base de clientes na Adstart (2ª compra, em risco, hibernando, VIP, carrinho, navegou sem comprar, comprou categoria X, sunset, opt-in da CDP, aniversariantes), mesmo que ele não diga "audiência" nem "MCP", e também quando o pedido for "cria as audiências do calendário/brief". Só cria com pedido explícito; para apenas dimensionar sem criar, a skill é adstart-audience-explorer; para a campanha que usa a audiência, adstart-journey-builder.'
---

# Audiências na Adstart (adstart-audience-builder)

Uma audiência é a lista de clientes que uma campanha vai atingir. Errar aqui custa caro dos dois lados: filtro largo demais manda promoção a quem comprou ontem e queima entregabilidade; filtro estreito demais devolve `customersCount: 0` e a campanha nunca sai. Por isso esta skill nunca cria no escuro: todo filtro passa pelo catálogo, pelo preview (total e amostra mostrados ao usuário) e pela checagem de duplicata antes do `create_audience`.

Esta é uma skill da camada "produzir": executa actions do MCP **só com pedido explícito** do usuário ("cria", "sobe", "pode criar"). Se o pedido for só "quantos clientes tem em risco?", dimensione com o preview e não crie nada.

Insumo opcional: se existir `audiencias-<slug>.md` (de `adstart-audience-explorer`) na pasta de trabalho, parta dos filtros e tamanhos já validados lá em vez de montar do zero; só confirme com um novo preview antes de criar.

## Antes de começar

Leia uma vez por sessão (caminhos relativos a esta pasta):

- `../../shared/message-brief.md`: o brief é a entrada. A seção "Segmento e audiência" diz segmento, tamanho estimado e supressões; você devolve o id.
- `../../shared/rfm-e-segmentos.md`: os cinco segmentos do plugin, o ciclo de recompra **C** e a correspondência com as categorias RFM nativas (`champion`, `loyal`, `potentialloyalist`, `new`, `promising`, `needsAttention`, `aboutToSleep`, `cantLooseThem`, `atRisk`, `hibernating`). Se o dossiê tiver a tabela "Segmentos do usuário" (loja com segmentação própria, importada por `adstart-crm-import`), valem os nomes e as regras dela: seção "Segmentos do usuário" desse arquivo. Nesse caso o filtro é o da coluna "Como montar na Adstart" e o nome segue `<Loja> | <nome do usuário> | <recorte>`.
- `../../shared/politica-de-oferta.md`: supressões obrigatórias em promoção (comprou nos últimos 7 dias, problema aberto, descadastrado, bounce, reclamação).
- `../../shared/mcp-fontes.md`: quirks gerais do MCP (datas UTC com `Z`, projeção do `return`).

Depois, `references/filtros-audiencia.md` (o contrato real de `filters`, verificado em 16 out 2026, com o que funciona e o que o validador rejeita), `references/audiencias-padrao.md` (as 10 audiências padrão de e-commerce com filtros exatos) e `references/mcp-workflow.md` (código de cada chamada).

## Fluxo

### 1. Business e brief

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Guarde `businessId`, `name` (o nome entra em todo nome de audiência) e `slug`.
2. Leia o brief (`brief-<slug>-<campanha>.md`) ou o calendário (`calendario-<slug>.md`). Para cada audiência pedida, extraia: segmento ou gatilho, recorte (categoria, UF, valor, janela), supressões e tamanho estimado. Sem brief, pergunte só o que bloqueia: qual segmento, qual janela em dias (ou o **C** do dossiê, se existir) e se há supressão além das obrigatórias.
3. Se o dossiê trouxe `repurchase_cycle_days` (C), use `1,5 × C` e `3 × C` nas janelas de recência. Sem dossiê, pergunte de quanto em quanto tempo o cliente volta a comprar; sem resposta, use o padrão do tipo de operação (`../../shared/tipos-de-operacao.md`) ou 60 dias, e diga que é premissa.

### 2. Catálogo e tags

Na primeira audiência da sessão, leia o catálogo com `get_audience_filter_catalog` seção por seção (`customer`, `orders`, `events`, `engagement`) e `detailLevel: "full"`, projetando `key`, `operators`, `valueType` e `notes` (código na referência). O catálogo é a fonte da verdade; `references/filtros-audiencia.md` é o espelho com o que foi testado. Se a audiência usa tag, `list_customer_tags` antes: o filtro `customerTag` compara com `label`/`slug` reais.

### 3. Montar os `filters`

Regras que o backend aplica e que a referência detalha:

- `filters` é `Array<Filter | Filter[]>`: itens do array externo são **AND**; um array interno é um grupo **OR**. Cada filtro é `{ key, operator: "and" | "or", conditions: [{ operator, value }] }`.
- `value` é **sempre string**, inclusive números e booleanos (`"2"`, `"true"`). Número cru é rejeitado antes de executar.
- Para OR entre categorias RFM, **no máximo 2 categorias por audiência**: grupo `[[{rfm atRisk}, {rfm cantLooseThem}]]` ou um filtro `rfm` com `operator: "or"` e 2 conditions (as duas formas funcionam). Com 3 ou mais categorias, as duas formas derrubam o backend (retestado em 16 out 2026): crie audiências separadas ou use o RFM próprio do dossiê.
- Recência: `purchasedDaysAgo` (comprou nos últimos N) e `notPurchasedDaysAgo` (não comprou nos últimos N), ambos `equal` com N em string. Combinados dão uma faixa ("comprou entre 8 e 45 dias atrás" = `purchasedDaysAgo 45` + `notPurchasedDaysAgo 7`).
- Contagem exata de pedidos: `totalOrdersCount` com `gte` e `lte` no mesmo filtro (`gte "1"` + `lte "1"` = exatamente 1).
- Janela por pedido (produto X nos últimos 60 dias): relação `orders` com `date inLast` **e** sub-relação `products` para campos de produto. Campo de produto direto na relação `orders` é rejeitado.
- A relação `events` (evento + janela de tempo) é **rejeitada pelo validador** em todas as formas, inclusive o exemplo do catálogo. Use as chaves simples da seção `events` (`added_to_cart`, `product_viewed`, `category_viewed`, `page_viewed`), que não têm janela, e diga isso ao usuário.
- Não existe "não está na audiência Y". Supressão que o filtro não expressa (opt-out, reclamação, bounce, pedido com problema) vira **audiência separada** de supressão (CDP `standard_customer_object` com `email_optin false`, por exemplo) e o `adstart-journey-builder` a usa num nó de decisão `audience`. A supressão "comprou nos últimos 7 dias" entra no próprio filtro (`notPurchasedDaysAgo "7"`).
- Audiência da CDP (`source: "custom_object"`): `list_custom_object_audience_sources` → `sources[].id` como `customObjectDefinitionId` e filtros `{ type: "field", apiName, operator: equals|contains|gte|lte|in, value }` (aqui `value` segue o tipo do campo). O objeto padrão `standard_customer_object` tem `email_optin`, `whatsapp_optin`, `sms_optin`, `app_push_optin`, `rfm_category_label`, `ltv`, `orders_amount`, `first_ordered_at`. Atenção: os valores de `rfm_category_label` são `potentialLoyalist`, `needAttention`, `cantLoose` (camelCase), diferentes dos do filtro `rfm` de `source: customers`.

Parta sempre de `references/audiencias-padrao.md` e ajuste janelas, valores e categoria. Não invente `key`, operador ou valor: se não está no catálogo nem na referência, não use.

Do brief para a audiência padrão (detalhes e JSON na referência):

| Segmento ou gatilho no brief | Audiência padrão | Chaves que carregam o recorte |
|---|---|---|
| Novo (2ª compra) | 1. Novo → 2ª compra | `totalOrdersCount` 1 exato, `purchasedDaysAgo` 1,5C, `notPurchasedDaysAgo` 7 |
| Em risco (alto valor ou todos) | 2. Em risco de alto valor | `notPurchasedDaysAgo` 1,5C + `purchasedDaysAgo` 3C (+ `totalOrderValue` M80) ou grupo OR `rfm` |
| Hibernando | 3. Hibernando | `totalOrdersCount` ≥ 1, `notPurchasedDaysAgo` 3C, `purchasedDaysAgo` 730 |
| Campeão / VIP | 4. VIP / Campeão | `totalOrdersCount` ≥ 3, `totalOrderValue` M80, `purchasedDaysAgo` 1,5C ou `rfm champion` |
| Carrinho (promoção, popup) | 5. Carrinho sem compra | `added_to_cart`, `notPurchasedDaysAgo` 7 (recuperação em tempo real é gatilho `cart` na campanha) |
| Navegou categoria/produto | 6. Navegou sem comprar | `category_viewed` / `product_viewed` contains, sem janela |
| Comprou categoria X (cross-sell, reposição) | 7. Comprou categoria X | relação `orders` + `date inLast` + sub-relação `products` |
| Sunset / exclusão | 8. Sunset | `emailNotOpenedDaysAgo`, `emailNotClickedDaysAgo`, `notPurchasedDaysAgo` |
| Lead (boas-vindas) | 9. Leads | `neverPurchased` |
| Supressão / consentimento | 10. CDP | `standard_customer_object`: `email_optin`, `whatsapp_optin` + `*_optin_source` |
| Aniversariantes, UF, tag | seção `customer` | `birthdayMonth`, `customerState` (`or` com várias UFs), `customerTag` |

### 4. Preview e conferência com o usuário

`preview_audience_customers` com os `filters` e `recordsPerPage: 5`. Mostre ao usuário o `total` e a amostra (`fullName`, `ordersAmount`, `ltv`, `rfmCategory`, `customerTags`; o preview não traz email nem telefone) e compare com o tamanho estimado do brief:

- `total: 0` em loja com pedidos: o filtro está errado ou a plataforma não calculou RFM. Teste cada filtro sozinho numa chamada só (código na referência) para achar o que zera. Não crie audiência vazia "para depois".
- `total` muito maior que o estimado: faltou supressão ou a janela está larga.
- Divergência grande entre RFM nativo e segmento do dossiê: confie no preview para o tamanho, no dossiê para a estratégia, e registre no brief.

Conte todas as audiências do pedido num único `execute` (uma chamada de preview por audiência) e apresente uma tabela: nome proposto, filtros em uma linha, total, estimado, observação. Só então peça o "pode criar" se ele ainda não veio.

### 5. Duplicata e nome

`list_audiences` projetando `id`, `name`, `source`, `customersCount`, `filters`. Existe duplicata quando os `filters` são iguais (compare o JSON normalizado) ou o nome já segue o mesmo padrão com o mesmo recorte. Reaproveite o id e diga ao usuário, em vez de criar outra: duas audiências iguais com nomes diferentes viram duas campanhas para a mesma base.

Nome: `<Loja> | <Segmento ou gatilho> | <recorte>`. Exemplos: `Casa Verde | Novo | 2ª compra 8-45d`, `Casa Verde | Em risco | alto valor ≥ R$ 500`, `Casa Verde | Comprou categoria | Vestidos 90d`, `Casa Verde | Supressão | sem opt-in email`. O recorte carrega a janela e o valor para que o nome continue verdadeiro quando a loja tiver 40 audiências.

### 6. Criar e acompanhar

1. `create_audience` com `name`, `filters` e, na CDP, `source` e `customObjectDefinitionId`. Guarde `audienceId`.
2. A agregação é assíncrona: `get_audience` até `aggregationStatus: "READY"`; mostre `customersCount`, `aggregationProcessedCount`/`aggregationTotalCount`. Se o `customersCount` final divergir do `total` do preview, diga.
3. Escreva no brief, na seção "Segmento e audiência": `Audiência na Adstart: <nome> / <id> · tamanho real: <n> (<data>)` e as supressões que ficaram em audiência separada. É o contrato com o `adstart-journey-builder`; sem o id no brief, ele pergunta de novo.
4. Não crie campanha nem nó aqui. Se o usuário pedir "e já monta a campanha", aponte o `adstart-journey-builder`.

### 7. Relatar

Formato fixo, curto, que o usuário cola no brief ou manda para quem monta a campanha:

```markdown
## Audiências criadas: <Loja> (<data>)
| Audiência | id | Filtros (resumo) | Preview | customersCount | Obs. |
|---|---|---|---|---|---|
| Casa Verde | Em risco | alto valor ≥ R$ 500 | aud_xxx | sem compra 90-180d, total ≥ 500 | 412 | 412 (READY) | — |
| Casa Verde | Supressão | sem opt-in email | aud_yyy | CDP email_optin = false | 1.208 | 1.208 | usar no nó `audience` |

Premissas: C = 60 dias (padrão do plugin); M80 = R$ 500 (dossiê). Reaproveitadas: <nome / id>.
Não criadas: <nome> (preview 0; motivo). Pendências: <categoria da plataforma ausente; evento sem janela>.
Próximo passo: adstart-journey-builder com os ids acima.
```

Lembre o usuário de que não existe exclusão de audiência pelo MCP: audiências erradas ficam na conta, por isso o preview vem antes. Se alguma ficou errada, diga o nome para ele apagar na interface.

## Limitações verificadas (backend, 16 out 2026)

- Relação `events` (`{ type: "relation", relation: "events", ... }`) rejeitada pelo validador de entrada em todas as variações testadas. Navegação só pelas chaves simples, sem janela.
- 3 ou mais categorias `rfm` na mesma audiência (em qualquer forma): "Falha na chamada ao backend". Limite a 2 por audiência.
- `value` numérico cru (`2` em vez de `"2"`) rejeitado. Na CDP (`type: "field"`) o valor segue o tipo do campo (`true`, `2`).
- Campo de produto (`productName`, `platformSkuId`, `quantity`, `paidPrice`) direto na relação `orders` é rejeitado; precisa da sub-relação `products`.
- `purchaseProductCategory` depende da categoria que a plataforma envia; em lojas sem categoria, o `total` volta 0 e a alternativa é `purchaseProductName contains`.
- `rfm` com valor fora da lista (ex.: `"vip"`) não dá erro: devolve 0. Confira a grafia (`potentialloyalist`, `cantLooseThem`, `needsAttention`).
- Não existe capability para apagar, renomear ou editar audiência. Cada `create_audience` é permanente pelo MCP.
- Em loja sem pedidos todo filtro de compra e RFM devolve 0; só `neverPurchased`, engajamento e CDP contam.

## Referências

- `references/filtros-audiencia.md`: contrato de `filters`, todas as chaves por seção com operadores e valores, formas testadas que passam e que falham.
- `references/audiencias-padrao.md`: 10 audiências padrão (2ª compra, em risco alto valor, hibernando, VIP, carrinho, navegou sem comprar, comprou categoria X, sunset, leads, supressão de opt-in) com filtros exatos e o que ajustar por loja.
- `references/mcp-workflow.md`: código de catálogo, preview em lote, isolamento de filtro que zera, duplicata, criação, acompanhamento e CDP.
- `evals/evals.json`: prompts de teste.
