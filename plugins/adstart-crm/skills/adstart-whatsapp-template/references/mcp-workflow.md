# Fluxo no MCP para templates de WhatsApp

Todas as chamadas passam por `execute` do MCP da Adstart (Code Mode) com o `businessId` da loja escolhida. Dentro do código, `await tools.call_tool({ capabilityId, input })` e `return` só do que vai ler. Nunca invente ids: `requestId` e `whatsappMessageTemplateId` vêm sempre de uma chamada anterior. Tudo abaixo foi conferido com `get_schema` (detail `full`) e com o catálogo `get_whatsapp_template_creation_catalog` em 16 out 2026, numa conta de teste.

## Sumário

1. Catálogo
2. Templates existentes (reaproveitar)
3. Contrato de `create_whatsapp_template_request`
4. `body_variables`
5. Botões
6. Mídia de header
7. Criar, acompanhar a request e o status da Meta
8. Vínculo na campanha (responsabilidade do journey-builder)
9. Erros e situações comuns

## 1. Catálogo

```js
const c = await tools.call_tool({ capabilityId: "get_whatsapp_template_creation_catalog", input: { detailLevel: "full" } });
return { fields: c.creationRequestContract.fields.map(f => ({ name: f.name, required: f.required, options: f.options })), rules: c.creationRequestContract.rules, variables: c.bodyVariables.map(v => v.value), buttons: c.buttons.map(b => b.value), media: c.media.map(m => m.value), statuses: c.lifecycle.statuses };
```

`section` aceita `overview`, `bodyVariables`, `buttons`, `media` ou `lifecycle` para detalhar uma parte. A resposta `full` sem `section` tem ~8 KB e pode ser devolvida inteira, mas projetar evita ruído.

## 2. Templates existentes

```js
const r = await tools.call_tool({ capabilityId: "list_whatsapp_templates", input: {} });
const all = r.whatsappMessageTemplates || [];
const byStatus = {}; for (const t of all) byStatus[t.templateStatus] = (byStatus[t.templateStatus] || 0) + 1;
const approved = all.filter(t => t.templateStatus === "approved").map(t => ({ id: t.id, name: t.name, category: t.templateCategory, vars: (t.bodyVariables || []).map(v => v.type), buttons: (t.buttons || []).map(b => b.text), body: (t.body || "").slice(0, 200) }));
return { total: all.length, byStatus, approved };
```

Campos de cada template: `id`, `name`, `body`, `category`, `templateCategory`, `bodyVariables[]` (`type`, `example`, `order`, `fallback`, `metadata`), `footer`, `buttons[]` (`text`, `url` já com UTMs), `templateStatus`, `staticFileData` (`url`, `fileId`, `fileType`), `generatedVideoConfig`. Sem paginação (dezenas de templates voltam de uma vez). Filtros opcionais: `templateVariablesToFilter` (string separada por vírgula) e `templatesWithUnknownVariablesOnly: true`, útil para achar templates que ainda dependem de preenchimento humano.

Reaproveite quando um `approved` tem o mesmo arquétipo, a mesma oferta e os mesmos tipos de variável. Se só o cupom ou a data mudam, ainda assim é um template novo (o texto aprovado é imutável); nesse caso escreva a oferta de um jeito que dure ("seu cupom de boas-vindas", com o código na variável `cdp` ou no botão), quando a estratégia permitir.

## 3. Contrato de `create_whatsapp_template_request`

| Campo | Obrigatório | Formato verificado |
|---|---|---|
| `name` | sim | nome técnico único no business, `snake_case` (`casaverde_carrinho_e2_2026_10`) |
| `body` | sim | texto para a Meta, placeholders numéricos sequenciais `{{1}}`, `{{2}}` |
| `template_category` | sim | `marketing`, `utility` ou `authentication` |
| `body_variables` | sim | um item por placeholder: `{ order, type, example, metadata? }` |
| `buttons` | sim | `[]` quando não há botão; cada item `{ text, static: { url } }` ou `{ text, dynamic: { type, order } }` |
| `message_campaign_name` | não | nome da campanha; o backend o usa como `utm_campaign` dos botões estáticos |
| `static_file_data` | não | `{ url, file_id, file_type: "image" \| "video" \| "document", file_name? }`; `document` exige `file_name` terminado em `.pdf` |
| `generated_video_config` | não | `{ subtitle, video_file_id, voice_id, video_file_url }`; só com vídeo já gerado na plataforma |

Saída: `{ requestId, status }` (status inicial `queued`).

Formatação do body: a Meta aceita `*negrito*`, `_itálico_` e quebras de linha `\n`; os templates aprovados da conta usam negrito na primeira linha e emoji com moderação. Use negrito uma vez (a loja ou a oferta), nunca em frases inteiras.

## 4. `body_variables`

Tipos aceitos (`options` do catálogo):

| `type` | O que a plataforma preenche | `example` recomendado | Observação |
|---|---|---|---|
| `customerFirstName` | primeiro nome do cliente | `Maria` | o mais usado; escreva a frase para funcionar vazia |
| `platformOrderId` | id do pedido no e-commerce | `12345` | só em `utility` pós-compra, para quem já tem pedido |
| `invoiceLink` | link de pagamento/boleto/fatura | `https://loja.com/fatura/123` | corpo ou botão dinâmico |
| `orderTrackingLink` | link de rastreio | `https://loja.com/rastreio/123` | corpo ou botão dinâmico |
| `paymentLink` | link de pagamento | `https://loja.com/pagar/123` | corpo ou botão dinâmico |
| `cartLink` | link do carrinho aberto | `https://loja.com/carrinho` | prefira o botão dinâmico ao placeholder no corpo |
| `cdp` | campo de um registro da CDP | `Vestidos` | **obrigatório** `metadata: { fieldApiName }`; confirme o api name com `get_custom_object_schema` |
| `unknown` | nada: alguém preenche depois | — | evite em campanha automática |

```js
// exemplo completo (do catálogo)
body_variables: [
  { order: 1, type: "customerFirstName", example: "Maria" },
  { order: 2, type: "cartLink", example: "https://loja.com/carrinho" },
  { order: 3, type: "cdp", metadata: { fieldApiName: "favorite_category" }, example: "Vestidos" }
]
```

`order` começa em 1 e segue a ordem dos placeholders no body. `fallback` não está no contrato de entrada (os templates existentes mostram `fallback: null`).

## 5. Botões

| Tipo | Formato | Quando |
|---|---|---|
| estático | `{ text: "Ver a coleção", static: { url: "https://loja.com/terra" } }` | coleção, landing, home, ajuda. O backend acrescenta `utm_source`, `utm_medium=whatsapp`, `utm_campaign=<message_campaign_name>` e `utm_content=<name>` (observado nos templates listados) |
| `dynamic.cartLink` | `{ text: "Finalizar compra", dynamic: { type: "cartLink", order: 1 } }` | carrinho abandonado |
| `dynamic.paymentLink` | `{ text: "Pagar agora", dynamic: { type: "paymentLink", order: 1 } }` | pagamento pendente |
| `dynamic.orderTrackingLink` | `{ text: "Rastrear pedido", dynamic: { type: "orderTrackingLink", order: 1 } }` | pós-compra |
| `dynamic.invoiceLink` | `{ text: "Ver boleto", dynamic: { type: "invoiceLink", order: 1 } }` | boleto/fatura |

O `order` do botão dinâmico é independente do `order` das `body_variables` (texto do catálogo). Um botão por template é o padrão desta skill; o catálogo não limita a quantidade, a Meta aceita até 2 botões de URL, mas dois destinos dividem o clique. Não ponha UTM à mão em URL estática (duplicaria a do backend).

## 6. Mídia de header

```js
static_file_data: { url: "https://cdn.loja.com/hero.jpg", file_id: "<id do arquivo na plataforma>", file_type: "image" }
```

Não existe capability de upload: `file_id` e `url` vêm de um arquivo que já está na plataforma (os templates listados mostram URLs em `adstart-cdn.s3.sa-east-1.amazonaws.com`). Sem `file_id`, crie sem header e registre a mídia como pendência. Imagem para promoção e lançamento (foto do produto ou campanha, horizontal); documento `.pdf` para catálogo; vídeo só se já existir. Mídia aumenta a chance de leitura, mas também o tamanho do que a Meta avalia: a imagem precisa ser da loja, sem texto promocional em caixa alta.

## 7. Criar, acompanhar a request e o status da Meta

Só com pedido explícito do usuário. Uma request por template; não repita após erro ou timeout sem antes conferir `list_whatsapp_templates` pelo `name`.

```js
const req = await tools.call_tool({ capabilityId: "create_whatsapp_template_request", input: {
  name: "casaverde_carrinho_e2_2026_10",
  body: "Oi, {{1}}! Aqui é a Ana, da Casa Verde.\nSeu carrinho continua guardado, com frete grátis acima de R$ 199.\nQuer que eu finalize para você? É só tocar no botão.",
  template_category: "marketing",
  body_variables: [{ order: 1, type: "customerFirstName", example: "Maria" }],
  buttons: [{ text: "Finalizar compra", dynamic: { type: "cartLink", order: 1 } }],
  message_campaign_name: "Casa Verde | Carrinho abandonado"
}});
return { requestId: req.requestId, status: req.status };
```

```js
// poll da request (status: queued → processing → completed | failed)
const r = await tools.call_tool({ capabilityId: "get_whatsapp_template_request", input: { requestId: "ID" } });
return { status: r.status, templateId: r.whatsappMessageTemplateId, message: r.message };
```

```js
// status da Meta
const t = (await tools.call_tool({ capabilityId: "get_whatsapp_template", input: { whatsappMessageTemplateId: "ID" } })).whatsappMessageTemplate;
return { id: t.id, name: t.name, templateStatus: t.templateStatus, category: t.templateCategory, vars: t.bodyVariables, buttons: t.buttons, footer: t.footer, media: t.staticFileData };
```

Status possíveis do template (catálogo): `pending`, `approved`, `rejected`, `paused`, `disabled`, `inAppeal`, `pendingDeletion`, `deleted`, `limitExceeded`. Só `approved` envia. `paused`/`disabled` indicam qualidade baixa (muitos bloqueios): não reative a campanha sem rever o texto e a audiência. `limitExceeded` é o limite de templates da conta na Meta: reaproveite ou exclua na interface.

Faça 2 ou 3 consultas de `get_whatsapp_template` com intervalo (a aprovação da Meta leva de minutos a dias) e depois devolva o id e o status ao usuário com a instrução: "a campanha só pode ser ativada quando `templateStatus` for `approved`".

## 8. Vínculo na campanha

Responsabilidade de `adstart-journey-builder`. Para referência, o nó é `add_message_campaign_flow_node` com `nodeOptions: { whatsappTemplateId }` (sem campo `type`), e o filtro `isInBusinessHours` existe como nó de decisão para respeitar horário comercial. Não crie nós aqui.

## 9. Erros e situações comuns

| Sintoma | Causa provável | Correção |
|---|---|---|
| request `failed` com `message` sobre variável | placeholder sem item em `body_variables`, `order` fora de sequência, ou `cdp` sem `metadata.fieldApiName` | reconte os placeholders; um item por `{{n}}` |
| request `failed` sobre nome | `name` já existe ou tem caractere fora de `snake_case` | novo nome com etapa e data |
| `templateStatus: rejected` | texto fora das regras da Meta (caixa alta, placeholder nas pontas, exemplo irreal, categoria errada) | veja `aprovacao-meta.md`; crie com outro `name` |
| `templateStatus: pending` por mais de 24 h | fila da Meta ou revisão manual | aguarde; não crie duplicata |
| botão estático com UTM duplicada | UTM escrita à mão na URL | envie a URL limpa |
| `BACKEND_UNAVAILABLE` na criação | timeout | antes de repetir, `list_whatsapp_templates` filtrando pelo `name` |
