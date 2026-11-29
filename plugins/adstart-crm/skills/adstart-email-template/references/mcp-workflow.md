# Fluxo no MCP da Adstart

Todas as chamadas passam por `execute` do MCP da Adstart (Code Mode) com o `businessId` da loja escolhida. Dentro do código, use `await tools.call_tool({ capabilityId, input })` e `return` o que precisar ler. Nunca invente ids: feedId, itemId, emailMessageTemplateId e messageCampaignId vêm sempre de uma chamada anterior.

## Sumário

1. Descobrir o business
2. Catálogo do builder
3. Produtos do feed (para `Products`)
4. Variáveis de personalização
5. Criar o template
6. Atualizar um template
7. Campanha e nós
8. Erros comuns

## 1. Descobrir o business

```js
return await tools.call_tool({ capabilityId: "list_businesses", input: {} });
```

Guarde `id`, `name` e `websiteUrl`. O `websiteUrl` é a fonte do kit de marca quando o usuário não passa nada.

## 2. Catálogo do builder

A resposta completa inclui o `jsonSchema` inteiro (~190 KB) e estoura a tool. Projete sempre:

```js
// resumo dos componentes (leve)
const c = await tools.call_tool({ capabilityId: "get_email_template_builder_catalog", input: {} });
return { contract: c.documentContract, components: c.components.map(x => ({ type: x.type, required: x.requiredProps, optional: x.optionalProps, notes: x.notes })) };
```

```js
// detalhe de um componente
const c = await tools.call_tool({ capabilityId: "get_email_template_builder_catalog", input: { componentType: "Coupon", detailLevel: "full" } });
return c.components;
```

`componentType` aceita: Text, Heading, Button, Image, Divider, ColumnsContainer, Html, Menu, Social, Products, SmartProducts, Coupon. O detalhe de `SmartProducts` às vezes falha no backend e o de `Products` pode voltar genérico; nesses casos use `references/components.md`. O `jsonSchema` também descreve um tipo `Countdown` (props `targetDateTime`, `timezone`, `locale`, `showLabels`, `labels`, `imageToken`), mas o catálogo não o lista e nenhuma capability gera `imageToken`: não use até o catálogo documentá-lo. O catálogo é a fonte da verdade; `references/components.md` é um espelho dele com orientação de uso.

## 3. Produtos do feed

Templates existentes, projetados (a lista completa tem centenas de itens e estoura a tool):

```js
const r = await tools.call_tool({ capabilityId: "list_email_templates", input: {} });
const all = r.emailMessageTemplates || [];
const pub = all.filter(t => t.status === "published").slice(0, 10).map(t => ({ id: t.id, name: t.name, subject: t.subject, preheader: t.preheader, variables: t.variables }));
return { total: all.length, published: all.filter(t => t.status === "published").length, sample: pub };
```

Feed:

```js
const feeds = await tools.call_tool({ capabilityId: "list_product_feeds", input: {} });
const feed = feeds.productFeeds.find(f => f.status === "active");
const page = await tools.call_tool({ capabilityId: "list_product_feed_items", input: { feedId: feed.id, search: "tênis", page: 1, recordsPerPage: 20 } });
return { feedId: feed.id, currency: feed.currency, items: page.items.map(i => ({ itemId: i.itemId, title: i.title, priceAmount: i.priceAmount, salePriceAmount: i.salePriceAmount, imageLink: i.imageLink, link: i.link })) };
```

- Use o item **inteiro** retornado como snapshot em `selectedProducts`; o renderer não consulta o feed na hora de renderizar.
- `selectedProductIds` repete os `itemId` na ordem visual desejada.
- Máximo 4 produtos por bloco `Products`. Para mais, use dois blocos com um `Heading` entre eles.
- Prefira itens com `imageLink` válido e preço coerente. Se `salePriceAmount` existir e for menor que `priceAmount`, o card mostra "De/Por"; para esconder a comparação, `template.visibility.showPriceComparison: false`.
- Feed inutilizável (vazio, menos de 3 itens reais, ou itens de teste com `placehold.co`, `example.com`, "E2E"/"teste" no título): não monte `Products` com lixo para "cumprir o pedido". Diga ao usuário o que o feed tem, use `SmartProducts` se fizer sentido, ou peça os produtos (nome, link, imagem, preço) e monte com `Image` + `Text` + `Button` por produto.
- Projete o `return`: só os campos que vai usar e no máximo 20 itens por chamada.

## 4. Variáveis de personalização

Placeholders no texto usam chaves duplas. Os que o catálogo documenta:

| Placeholder | Onde usar | Declaração em `variables` |
|---|---|---|
| `{{first_name}}` | `Text`, `Heading`, `subject`, `preheader` | `{ "type": "firstName", "order": 1, "example": "Maria", "fallback": "Oi", "metadata": null }` |
| `{{cartLink}}` | **não use**: derruba o backend na criação (verificado em 16 out 2026) | — |
| `{{cart_link}}` | passa cru para o `href`; substituição no envio não confirmada | — |
| campo da CDP | `Text` | `{ "type": "cdp", "order": 2, "example": "Vestidos", "fallback": null, "metadata": { "fieldApiName": "favorite_category" } }` |

**Estado real em 16 out 2026**: `create_email_template_from_builder_document` aceita o campo `variables` mas salva o template com `variables: []`, e `update_email_template_from_builder_document` com `variables` devolve `BACKEND_REJECTED`. Ou seja, a declaração acima é o shape que a plataforma usa (templates feitos no editor a têm), mas pelo MCP ela não persiste. Enquanto isso não mudar: envie o template sem `variables`, use `{{first_name}}` só se o usuário aceitar configurar a variável no editor depois, e registre isso na `description`. Reteste de tempos em tempos: crie um template mínimo com `variables` e confira em `list_email_templates` se o campo voltou preenchido.

Esse é o formato observado em templates existentes (`list_email_templates` devolve `variables` de cada um). Outros tipos vistos em templates da plataforma: `fullName`, `lastName`, `email`. Antes de usar um tipo que não está na tabela, consulte um template existente que o use e copie o shape. Variáveis de tipo `cdp` sem `metadata.fieldApiName` são rejeitadas.

`fallback` é o texto que entra no lugar do placeholder quando o dado falta (semântica esperada; não verificável pelo MCP enquanto `variables` não persistir). Escolha um fallback que caiba gramaticalmente no mesmo lugar: "{{first_name}}, seu carrinho está aqui" com fallback "Oi" vira "Oi, seu carrinho está aqui"; "Oi, {{first_name}}!" com fallback "tudo bem" vira "Oi, tudo bem!". Nunca deixe `fallback: null` com o nome no início de frase.

## 5. Criar o template

```js
const document = { /* EmailEditorDocument montado e validado */ };
const res = await tools.call_tool({
  capabilityId: "create_email_template_from_builder_document",
  input: {
    name: "Casa Verde | Carrinho abandonado | E1 (1h)",
    subject: "Seu carrinho está te esperando",
    preheader: "Separamos tudo. Falta só você confirmar.",
    description: "Objetivo: recuperar carrinho. Audiência: trigger cart, 1h após abandono. Pendências: trocar a URL do botão pelo link dinâmico do carrinho no editor; configurar a variável first_name no editor se quiser saudação com nome.",
    document,
    locale: "pt-BR"
  }
});
return { id: res.emailMessageTemplateId, htmlLength: res.html.length, htmlHead: res.html.slice(0, 400) };
```

- O backend valida o document, acrescenta o footer de unsubscribe no `locale` informado, renderiza o HTML e salva json + html.
- Não devolva o HTML inteiro pelo `return` se ele for grande; devolva o tamanho e um trecho. Se o usuário quiser ver, peça o HTML em uma chamada separada, salve em arquivo e abra no browser.
- Nome do template: `<Loja> | <Objetivo> | <Variante, posição no fluxo ou data>`. Isso facilita achar o template no editor e em `list_email_templates`.
- `description` é o lugar para registrar o que ficou pendente (cupom a confirmar, data, produto). Templates de IA com pendência explícita evitam envio errado.

## 6. Atualizar um template

```js
return await tools.call_tool({
  capabilityId: "update_email_template_from_builder_document",
  input: { emailMessageTemplateId: "ID", document, subject: "...", preheader: "...", variables: [...], locale: "pt-BR" }
});
```

Envie o document completo (não é patch). Use para corrigir texto, trocar produto ou cor. Não crie um segundo template para uma correção.

## 7. Campanha e nós (responsabilidade de `adstart-journey-builder`)

Campanhas são multicanal; o grafo (email, WhatsApp, SMS, push, esperas, decisões, A/B) é montado pela skill `adstart-journey-builder` do plugin `adstart-crm` (contrato completo de campanha, nós e edges em `adstart-crm/skills/adstart-journey-builder/references/mcp-workflow.md`). Use esta seção só se ela não estiver disponível e o usuário pedir a campanha. Sequência para um fluxo simples de carrinho abandonado com um email:

```js
const camp = await tools.call_tool({ capabilityId: "create_message_campaign_draft", input: {
  name: "Casa Verde | Carrinho abandonado", scheduling: "continuous", trigger: "cart"
}});
const campaignId = camp.messageCampaign.id;

const wait1 = await tools.call_tool({ capabilityId: "add_message_campaign_flow_node", input: {
  messageCampaignId: campaignId, nodeOptions: { secondsToWait: 3600 }, setAsInitialNode: true
}});
const check1 = await tools.call_tool({ capabilityId: "add_message_campaign_flow_node", input: {
  messageCampaignId: campaignId, fromNodeId: wait1.nodeId, nodeOptions: { filter: "customerCartIsOpen" }
}});
const email1 = await tools.call_tool({ capabilityId: "add_message_campaign_flow_node", input: {
  messageCampaignId: campaignId, fromNodeId: check1.nodeId, edgeOptions: { decisionEdgeValue: true }, nodeOptions: { emailTemplateId: "TEMPLATE_1" }
  // [verificar: shape de edgeOptions inferido das edges reais do grafo ({ decisionEdgeValue: true | false | null }); a criação de ramo não foi testada]
}});
return { campaignId, nodes: [wait1.nodeId, check1.nodeId, email1.nodeId] };
```

- `scheduling`: `continuous` para fluxos por gatilho (carrinho, audiência), `once` para disparo agendado (`scheduledTime` ISO-8601), `immediately` para envio na ativação.
- `trigger`: `cart`, `audience` ou `unauthenticatedDevice`. Para promoções e newsletters, crie a audiência antes (`get_audience_filter_catalog` → `preview_audience_customers` → `create_audience`) e passe `audienceId`.
- Filtros de decisão úteis: `customerCartIsOpen`, `isCustomerPlacedOrder`, `hasCustomerEmail`, `hasCustomerPlacedAnyOrder`, `isInBusinessHours`. Depois do primeiro ramo, leia `get_message_campaign_graph`: se a edge vier com `decisionEdgeValue: null`, corrija com `update_message_campaign_edge`; se o backend rejeitar, deixe o ramo para a interface e registre. A jornada completa (esperas, decisões, A/B, tags, checklist pré-ativação) é da skill `adstart-journey-builder`.
- A campanha nasce em rascunho. Ativar é `update_message_campaign` com `status: "active"`, e só com pedido explícito do usuário, depois de ele revisar o template na interface.
- Não há capability para apagar template de email. Cada criação fica na conta; por isso não crie "versões" para comparar, use `update_*`.

## 8. Erros comuns

| Sintoma | Causa provável | Correção |
|---|---|---|
| `BACKEND_UNAVAILABLE` ao criar, mas leituras funcionam | `{{cartLink}}` em alguma URL do document (verificado) | troque pela URL fixa do carrinho da loja e registre a pendência |
| `BACKEND_REJECTED` no `update_*` | campo `variables` no input (verificado) | reenvie sem `variables` |
| template salvo com `variables: []` | o builder ignora o campo (verificado) | personalização fica como pendência para o editor |
| "Todo childrenId referenciado deve corresponder a um bloco existente" | id em `childrenIds` ou em `columns[].childrenIds` sem bloco no document | rode `scripts/validate_document.py` |
| "childrenIds deve conter ao menos um bloco de conteúdo" | document só com root | adicione blocos |
| Entrada inválida em `ColumnsContainer` | `columns` ou `fixedWidths` sem 4 posições | sempre 4 itens; vazios como `{ "childrenIds": [] }` e `null` |
| `Products` renderiza vazio | `selectedProducts` sem snapshot ou `itemId` diferente de `selectedProductIds` | copie os itens de `list_product_feed_items` |
| Variável cdp rejeitada | falta `metadata.fieldApiName` | preencha com o api name do campo |
| `BACKEND_REJECTED` ao criar nó ou ativar | template ainda não publicado na interface | avise o usuário; publicação de email não está no MCP |
| Falha ao detalhar `SmartProducts` no catálogo | instabilidade do backend | use o contrato de `references/components.md`; a criação com SmartProducts funciona (verificado) |
| `BACKEND_UNAVAILABLE` diz "ações já iniciadas podem ter sido concluídas" | timeout ou crash | antes de repetir, `list_email_templates` projetado filtrando pelo `name`; só repita se não existir |
