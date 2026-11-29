# Fluxo no MCP: campanha, nós e edges

Todas as chamadas passam por `execute` do MCP da Adstart (Code Mode) com o `businessId` da loja escolhida. Dentro do código, `await tools.call_tool({ capabilityId, input })` e `return` só do que vai ler. Nunca invente ids: `messageCampaignId`, `nodeId`, `edgeId`, `audienceId`, `chatTagId` e os `*TemplateId` vêm sempre de uma chamada anterior ou do brief. Shapes marcados **[verificar]** foram inferidos de `get_schema` ou de grafos existentes, mas não executados em 16 out 2026.

## Sumário

1. Inventário antes de criar
2. Contrato da campanha
3. Contrato dos nós (shapes reais)
4. Contrato das edges e `edgeOptions`
5. Criar o grafo em lote
6. Ler e conferir o grafo
7. Corrigir
8. Clonar para trocar audiência
9. Ativar, pausar, apagar
10. Erros comuns

## 1. Inventário antes de criar

```js
const brief = { emails: ["EMAIL_ID_1"], whatsapp: ["WA_ID_1"], sms: ["SMS_ID_1"], push: [], audienceId: "AUD_ID", name: "Casa Verde | Carrinho abandonado" };
const camps = await tools.call_tool({ capabilityId: "list_message_campaigns", input: { statuses: ["active", "paused", "in-edition"], campaignName: brief.name.split(" | ")[1] } });
const em = await tools.call_tool({ capabilityId: "list_email_templates", input: {} });
const emails = (em.emailMessageTemplates || []).filter(t => brief.emails.includes(t.id)).map(t => ({ id: t.id, name: t.name, status: t.status, publishedAt: t.publishedAt, usesCartLink: t.usesCartLink, inActiveCampaign: t.alreadyUsedOnActiveCampaign }));
const wa = {};
for (const id of brief.whatsapp) { const g = await tools.call_tool({ capabilityId: "get_whatsapp_template", input: { whatsappMessageTemplateId: id } }); const t = g.whatsappMessageTemplate || g; wa[id] = { name: t.name, templateStatus: t.templateStatus, category: t.category, buttons: (t.buttons || []).length }; }
const sms = await tools.call_tool({ capabilityId: "list_sms_templates", input: {} });
const push = await tools.call_tool({ capabilityId: "list_push_templates", input: {} });
const aud = brief.audienceId ? (await tools.call_tool({ capabilityId: "get_audience", input: { audienceId: brief.audienceId } })).audience : null;
const tags = await tools.call_tool({ capabilityId: "list_customer_tags", input: {} });
return {
  similar: (camps.messageCampaigns || []).map(c => ({ id: c.id, name: c.name, status: c.status, trigger: c.trigger, scheduling: c.scheduling, audienceId: c.audienceId })),
  emails, whatsapp: wa,
  sms: (sms.smsTemplates || []).filter(t => brief.sms.includes(t.id)).map(t => ({ id: t.id, name: t.name })),
  push: (push.pushNotificationTemplates || []).filter(t => brief.push.includes(t.id)).map(t => ({ id: t.id, name: t.name, url: t.url })),
  audience: aud && { id: aud.id, name: aud.name, count: aud.customersCount, status: aud.aggregationStatus },
  tags: (tags.customerTags || []).map(t => ({ id: t.id, label: t.label, slug: t.slug })),
};
```

Leitura: email em `draft` ou WhatsApp fora de `approved` bloqueia a ativação, não a criação do rascunho. `inActiveCampaign: true` avisa que a peça já roda em outra campanha (a mesma base pode receber duas vezes). `list_message_campaigns` aceita `flowNodeElementTypes` (`wait`, `decision`, `whatsapp`, `email`, `sms`, `push`, `whatsappAudio`, `tag`) para achar campanhas parecidas para copiar o shape.

## 2. Contrato da campanha

`create_message_campaign_draft` (verificado no schema):

| campo | obrigatório | valores |
|---|---|---|
| `name` | sim | `<Loja> \| <Jornada> \| <etapas ou data>` |
| `scheduling` | sim | `immediately` (envia ao ativar), `continuous` (jornada por gatilho), `once` (agendada; exige `scheduledTime`) |
| `trigger` | não | `cart`, `audience`, `unauthenticatedDevice` (o grafo também mostra `orderStatusChanged` com `triggerValue`, mas o schema de criação não o aceita) |
| `audienceId` | não | obrigatório na prática com `trigger: "audience"` |
| `audienceEnrollmentMode` | não | `includeExistingMembers` (padrão; promoção) ou `newMembersOnly` (jornada: só quem entra na audiência depois da ativação) |
| `scheduledTime` | não | ISO-8601 UTC com `Z` (`2026-05-03T12:00:00.000Z` = 09:00 de Brasília) |

Saída: `messageCampaign.id`. A campanha nasce `status: "in-edition"` com `initialNodeId: null`.

Campos que o grafo devolve e o MCP **não** define: `entryMode` (`single` | `multiple`: se o cliente pode entrar mais de uma vez), `cooldownDurationValue` + `cooldownDurationUnit` (ex.: 3 `days` entre entradas), `utmConfig` (`{ parameters: [{ key, value, channels: ["email"] }] }`, também por nó), `priorityGroupId`. Configure na interface e deixe no checklist.

## 3. Contrato dos nós (shapes reais)

`add_message_campaign_flow_node`: `messageCampaignId`, `nodeOptions` com **exatamente uma** opção, `fromNodeId?`, `edgeOptions?`, `setAsInitialNode?`, `replaceInitialNode?`. Saída: `{ nodeId, edgeId? }`. Não existe campo `type`; o tipo é inferido.

| nodeOptions (entrada) | como o nó aparece em `get_message_campaign_graph` | notas |
|---|---|---|
| `{ secondsToWait: 3600 }` | `{ secondsToWait: 3600, waitConfig: { mode: "period", secondsToWait: 3600 } }` | esperas vistas: 3600, 43200, 61200, 86400, 108000, 259200, 432000, 604800 |
| `{ filter: "customerCartIsOpen" }` | `{ booleanDecisionFilter: "customerCartIsOpen" }` | também `isCustomerPlacedOrder`, `hasCustomerEmail`, `hasCustomerPlacedAnyOrder`, `hasOpenTicket`, `isInBusinessHours` |
| `{ filter: "audience" }` + metadata **[verificar]** | `{ booleanDecisionFilter: "audience", metadata: [AudienceFilters] }` ou `metadata: { source: "custom_object", objectApiName, objectDefinitionId, filters: [{ type: "field", apiName, operator, value }] }` | o grafo guarda os filtros em `metadata`; o schema não diz em que campo enviá-los (provável `nodeOptions.metadata`) |
| `{ filter: "hasCustomObjectRecord" }` + metadata **[verificar]** | `{ booleanDecisionFilter: "hasCustomObjectRecord", metadata: { source: "custom_object_record", objectApiName, conditions: [[{ type: "field", source: "context", apiName: "email", operator: "equals", contextPath: "customer.email" }]] } }` | schema: "envie metadata com source custom_object_record, objectApiName e condições equals fixed/context; conditions é AND externo e cada array interno é OR" |
| `{ emailTemplateId }` | `{ emailTemplateId, emailDomainId: null }` | domínio de envio se define na interface |
| `{ whatsappTemplateId }` | `{ whatsappTemplateId }` | só com `templateStatus: "approved"` |
| `{ smsTemplateId }` | `{ smsTemplateId }` | |
| `{ pushNotificationTemplateId }` | `{ pushNotificationTemplateId }` | |
| `{ chatTagId }` | `{ chatTagId }` | id de `list_customer_tags` |
| `{ abTestVariantsCount: 2 }` **[verificar]** | nenhum exemplo em campanha existente | 2 ou 3 variantes |
| `{ macro: { macroId, resultAlias?, variableMappings? } }` **[verificar]** | nenhum exemplo; não há capability para listar macros | não use sem `macroId` fornecido pelo usuário |

Semântica dos filtros de decisão (pelo nome; não há documentação além do schema): `isCustomerPlacedOrder` = fez pedido desde que entrou na campanha; `hasCustomerPlacedAnyOrder` = já comprou alguma vez; `customerCartIsOpen` = o carrinho que disparou ainda está aberto; `hasCustomerEmail` = tem email cadastrado; `hasOpenTicket` = tem atendimento aberto; `isInBusinessHours` = está no horário comercial configurado no business; `audience` = pertence aos filtros dados; `hasCustomObjectRecord` = existe registro no objeto da CDP que bate com o contexto do cliente.

`setAsInitialNode: true` no primeiro nó lógico. `replaceInitialNode: true` quando o novo nó substitui o inicial de uma campanha existente.

## 4. Contrato das edges e `edgeOptions`

Edge real: `{ id, messageCampaignId, fromNodeId, toNodeId, decisionEdgeValue: true | false | null }`. Edges que saem de espera ou de canal têm `decisionEdgeValue: null`; edges que saem de decisão têm `true` (ramo "sim") ou `false` (ramo "não"). Uma decisão com só a edge `true` significa "no ramo não, o cliente sai do fluxo" (padrão em carrinho: `customerCartIsOpen` false = comprou, fim).

`edgeOptions` **[verificar]**: o schema diz só "Opções da edge criada". Pelo shape real, a forma mais provável é:

```js
edgeOptions: { decisionEdgeValue: true }   // ramo sim
edgeOptions: { decisionEdgeValue: false }  // ramo não
```

A skill `adstart-email-template` (seção 7 do `mcp-workflow.md` dela) usa o mesmo shape inferido e aponta para esta referência. Procedimento seguro: crie o primeiro ramo com `{ decisionEdgeValue: true }`, leia o grafo; se a edge vier com `null`, tente `update_message_campaign_edge` com `edgeOptions: { decisionEdgeValue: true }`; se o backend rejeitar os dois, mostre o erro ao usuário e deixe o ramo para a interface, registrando no checklist. Não insista em variações inventadas.

## 5. Criar o grafo em lote

Um `execute` por campanha. Cada nó em `try/catch`, mapa de ids no `return`, e parada no primeiro erro para não criar nós órfãos.

```js
const ids = { email1: "EMAIL_ID", wa1: "WA_ID", sms1: "SMS_ID", tagComprou: "TAG_ID" };
const nodes = {}, edges = {}, errors = [];
const camp = await tools.call_tool({ capabilityId: "create_message_campaign_draft", input: { name: "Casa Verde | Carrinho abandonado | 1h email, 24h WhatsApp, 48h SMS", scheduling: "continuous", trigger: "cart" } });
const messageCampaignId = camp.messageCampaign.id;
const add = async (key, input) => {
  try { const r = await tools.call_tool({ capabilityId: "add_message_campaign_flow_node", input: { messageCampaignId, ...input } }); nodes[key] = r.nodeId; if (r.edgeId) edges[key] = r.edgeId; return r.nodeId; }
  catch (e) { errors.push({ key, error: String(e.message || e).slice(0, 300) }); throw e; }
};
try {
  await add("wait1", { nodeOptions: { secondsToWait: 3600 }, setAsInitialNode: true });
  await add("dec1", { fromNodeId: nodes.wait1, nodeOptions: { filter: "customerCartIsOpen" } });
  await add("email1", { fromNodeId: nodes.dec1, edgeOptions: { decisionEdgeValue: true }, nodeOptions: { emailTemplateId: ids.email1 } });
  await add("wait2", { fromNodeId: nodes.email1, nodeOptions: { secondsToWait: 82800 } });
  await add("dec2", { fromNodeId: nodes.wait2, nodeOptions: { filter: "customerCartIsOpen" } });
  await add("hours2", { fromNodeId: nodes.dec2, edgeOptions: { decisionEdgeValue: true }, nodeOptions: { filter: "isInBusinessHours" } });
  await add("wa1", { fromNodeId: nodes.hours2, edgeOptions: { decisionEdgeValue: true }, nodeOptions: { whatsappTemplateId: ids.wa1 } });
} catch (e) { /* já registrado em errors */ }
return { messageCampaignId, nodes, edges, errors };
```

Se `errors` não estiver vazio, leia o grafo (seção 6), mostre ao usuário o que foi criado e continue a partir do último nó bom num segundo `execute` (passando `messageCampaignId` e os `nodeId` já conhecidos). Não repita o `create_message_campaign_draft`.

## 6. Ler e conferir o grafo

```js
const g = await tools.call_tool({ capabilityId: "get_message_campaign_graph", input: { messageCampaignId: "CAMPAIGN_ID" } });
const kind = n => n.secondsToWait != null ? `wait ${n.secondsToWait}s` : n.booleanDecisionFilter ? `decision ${n.booleanDecisionFilter}` : n.emailTemplateId ? `email ${n.emailTemplateId}` : n.whatsappTemplateId ? `whatsapp ${n.whatsappTemplateId}` : n.smsTemplateId ? `sms ${n.smsTemplateId}` : n.pushNotificationTemplateId ? `push ${n.pushNotificationTemplateId}` : n.chatTagId ? `tag ${n.chatTagId}` : n.abTestVariantsCount ? `ab ${n.abTestVariantsCount}` : "?";
const c = g.campaign;
return {
  campaign: { id: c.id, name: c.name, status: c.status, trigger: c.trigger, scheduling: c.scheduling, audienceId: c.audienceId, enrollment: c.audienceEnrollmentMode, entryMode: c.entryMode, cooldown: [c.cooldownDurationValue, c.cooldownDurationUnit], scheduledTime: c.scheduledTime, initialNodeId: c.initialNodeId },
  nodes: (g.flowNodes || []).map(n => ({ id: n.id, kind: kind(n), metadata: n.metadata, errors: n.recentExecutionErrorGroups?.length || 0 })),
  edges: (g.edges || []).map(e => ({ id: e.id, from: e.fromNodeId, to: e.toNodeId, value: e.decisionEdgeValue })),
};
```

Conferências: `initialNodeId` não nulo e igual ao primeiro nó; toda edge que sai de `decision` tem `value` `true` ou `false` (nunca `null`); nenhum nó sem edge de entrada além do inicial; nenhum nó de canal com id diferente do brief; esperas somadas batem com o "Quando" do brief. Mostre em texto: `wait 3600s → decision customerCartIsOpen → [true] email X → wait 82800s → ...`.

## 7. Corrigir

```js
// trocar o template de um nó (nodeOptions com exatamente uma opção)
await tools.call_tool({ capabilityId: "update_message_campaign_flow_node", input: { flowNodeId: "NODE_ID", nodeOptions: { emailTemplateId: "NOVO_EMAIL_ID" } } });
// mudar a espera
await tools.call_tool({ capabilityId: "update_message_campaign_flow_node", input: { flowNodeId: "WAIT_ID", nodeOptions: { secondsToWait: 86400 } } });
// corrigir o ramo de uma edge [verificar shape]
await tools.call_tool({ capabilityId: "update_message_campaign_edge", input: { edgeId: "EDGE_ID", edgeOptions: { decisionEdgeValue: false } } });
// remover um ramo inteiro (nós + edges relacionadas)
await tools.call_tool({ capabilityId: "delete_message_campaign_flow_node_branch", input: { flowNodeIds: ["NODE_A", "NODE_B"] } });
// nó inicial
await tools.call_tool({ capabilityId: "update_message_campaign", input: { messageCampaignId: "CAMPAIGN_ID", initialNodeId: "NODE_ID" } });
return "ok";
```

Depois de qualquer correção, releia o grafo (seção 6). `delete_message_campaign_flow_node_branch` remove os nós listados e suas edges; os nós abaixo deles ficam órfãos se não estiverem na lista, então liste o ramo inteiro.

## 8. Clonar para trocar audiência

`update_message_campaign` não altera `audienceId`. Para a mesma jornada em outra audiência (ou para reaproveitar a promoção do mês passado):

```js
const r = await tools.call_tool({ capabilityId: "duplicate_message_campaign", input: {
  messageCampaignId: "CAMPAIGN_ID", name: "Casa Verde | Dia dos Pais | D-7 a D0 (clone de Dia das Mães)",
  audienceId: "NOVA_AUDIENCE_ID", trigger: "audience", scheduling: "once", scheduledTime: "2026-08-02T12:00:00.000Z", audienceEnrollmentMode: "includeExistingMembers"
} });
return { cloneId: r.messageCampaignId };
```

O clone preserva nós e edges (inclusive os templates: troque os que mudaram com `update_message_campaign_flow_node`). `audienceId: null` só quando o clone não deve ter audiência (ex.: virar `trigger: "cart"`).

## 9. Ativar, pausar, apagar (só com pedido explícito)

```js
await tools.call_tool({ capabilityId: "update_message_campaign", input: { messageCampaignId: "CAMPAIGN_ID", status: "active" } });   // só após o checklist e o "pode ativar"
await tools.call_tool({ capabilityId: "update_message_campaign", input: { messageCampaignId: "CAMPAIGN_ID", status: "paused" } });
await tools.call_tool({ capabilityId: "update_message_campaign", input: { messageCampaignId: "CAMPAIGN_ID", status: "deleted" } });
```

Para `scheduling: "once"`, `scheduledTime` pode ser ajustado aqui (UTC com `Z`). `update_message_campaign` sem nenhum campo manual "aciona auto update" (schema); não chame vazio.

## 10. Erros comuns

| Sintoma | Causa provável | Correção |
|---|---|---|
| `BACKEND_REJECTED` ao criar nó de email | template em `draft` ou id errado | `list_email_templates` projetado; publicar na interface |
| `BACKEND_REJECTED` ao criar nó de WhatsApp | `templateStatus` não é `approved` | `get_whatsapp_template`; esperar a Meta ou trocar o template |
| nó criado sem edge (`edgeId` ausente) | faltou `fromNodeId` | `add` de novo com `fromNodeId`, ou remova o órfão com `delete_message_campaign_flow_node_branch` |
| edge de decisão com `decisionEdgeValue: null` | `edgeOptions` ausente ou com shape errado | `update_message_campaign_edge` com `{ decisionEdgeValue }`; se rejeitar, interface |
| `nodeOptions deve informar exatamente uma opção` | duas chaves no `nodeOptions` (ex.: `filter` + `secondsToWait`) | um nó por opção |
| campanha ativa sem enviar | `initialNodeId` nulo, audiência com `customersCount: 0`, ou `newMembersOnly` sem entradas novas | `update_message_campaign` com `initialNodeId`; `get_audience`; rever `audienceEnrollmentMode` |
| `BACKEND_UNAVAILABLE` no meio do lote | timeout | `get_message_campaign_graph` antes de repetir; nunca repetir o `create_message_campaign_draft` |
| `scheduledTime` rejeitado | sem `Z` ou sem milissegundos | `2026-05-03T12:00:00.000Z` |
