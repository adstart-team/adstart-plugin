# Jornadas e campanhas

Quando ler: o usuário pede para criar, montar, configurar, ligar ou "subir" uma campanha, automação, fluxo, sequência ou disparo na Adstart (carrinho abandonado, boas-vindas, pós-compra, navegação, reativação, status de pedido, promoção de data), inclusive "manda esse email para a audiência X" ou "liga o WhatsApp 24 h depois"; ou pede para pausar, editar, clonar ou ativar uma campanha.

Na Adstart uma campanha é um grafo: cada nó envia por um canal, espera, decide ou marca uma tag, e cada edge diz para onde o cliente vai. Aqui se liga, na ordem que o brief decidiu, ids que já existem: peças (ver `email.md` e `whatsapp-sms-push.md`) e audiências (ver `audiencias.md`). O brief da campanha, com o mix de canal por etapa, vem de `calendario-e-ofertas.md`.

Três coisas separam uma jornada boa de uma que incomoda:

1. **Decidir antes de cada toque**: comprou? carrinho ainda aberto? tem email? é horário comercial?
2. **Esperar o tempo certo** entre toques.
3. **Sair do fluxo** assim que o objetivo foi atingido.

Um fluxo linear de três emails sem decisão manda "seu carrinho está esperando" para quem já pagou.

Regras de ação: cria só com pedido explícito ("monta", "cria", "pode subir"); tudo nasce como rascunho (`status: "in-edition"`); **a skill nunca ativa**: `status: "active"` não se envia pelo MCP, nem com pedido. Quem ativa é o usuário, na interface da Adstart, depois do checklist (seção 4) e de ver as peças.

## 1. Fluxo

### 1.1 Insumos e inventário

1. **Brief.** Para cada linha do mix de canal (etapa, quando, canal, condição, peça), confirme que existe id de peça. Linha sem id: pare e monte a peça antes (`email.md`, `whatsapp-sms-push.md`); nó sem template é erro na ativação, então nada de nó "para preencher depois". Audiência: id do brief ou de `list_audiences`.
2. **Padrão da carteira.** Se o `contexto-da-loja` (seção 8) define um grafo padrão da agência ou do grupo para aquela jornada, ele vem antes da biblioteca (seção 3): etapas, esperas e canal por etapa. Ids de peça, audiência e supressões são sempre os desta loja. Diga no desenho o que veio do padrão (ver `carteira.md`).
3. **Inventário numa chamada:**

```js
const b = { emails: ["EMAIL_ID_1"], whatsapp: ["WA_ID_1"], sms: ["SMS_ID_1"], push: [], audienceId: "AUD_ID", termo: "Carrinho" };
const camps = await tools.call_tool({ capabilityId: "list_message_campaigns", input: { statuses: ["active", "paused", "in-edition"], campaignName: b.termo } });
const em = await tools.call_tool({ capabilityId: "list_email_templates", input: {} });
const wa = {};
for (const id of b.whatsapp) { const g = await tools.call_tool({ capabilityId: "get_whatsapp_template", input: { whatsappMessageTemplateId: id } }); const t = g.whatsappMessageTemplate || g; wa[id] = { name: t.name, status: t.templateStatus, category: t.category, buttons: (t.buttons || []).length }; }
const sms = await tools.call_tool({ capabilityId: "list_sms_templates", input: {} });
const push = await tools.call_tool({ capabilityId: "list_push_templates", input: {} });
const aud = b.audienceId ? (await tools.call_tool({ capabilityId: "get_audience", input: { audienceId: b.audienceId } })).audience : null;
const tags = await tools.call_tool({ capabilityId: "list_customer_tags", input: {} });
return {
  similar: (camps.messageCampaigns || []).map(c => ({ id: c.id, name: c.name, status: c.status, trigger: c.trigger, scheduling: c.scheduling, audienceId: c.audienceId })),
  emails: (em.emailMessageTemplates || []).filter(t => b.emails.includes(t.id)).map(t => ({ id: t.id, name: t.name, status: t.status, publishedAt: t.publishedAt, usesCartLink: t.usesCartLink, emOutraAtiva: t.alreadyUsedOnActiveCampaign })),
  whatsapp: wa,
  sms: (sms.smsTemplates || []).filter(t => b.sms.includes(t.id)).map(t => ({ id: t.id, name: t.name })),
  push: (push.pushNotificationTemplates || []).filter(t => b.push.includes(t.id)).map(t => ({ id: t.id, name: t.name, url: t.url })),
  audience: aud && { id: aud.id, name: aud.name, count: aud.customersCount, status: aud.aggregationStatus },
  tags: (tags.customerTags || []).map(t => ({ id: t.id, label: t.label, slug: t.slug })),
};
```

Leitura: email em `draft` ou WhatsApp fora de `approved` bloqueia a ativação, não o rascunho. `emOutraAtiva: true` avisa que a peça já roda em outra campanha (a mesma base pode receber duas vezes). `list_message_campaigns` também aceita `flowNodeElementTypes` (`wait`, `decision`, `whatsapp`, `email`, `sms`, `push`, `whatsappAudio`, `tag`) para achar campanhas parecidas. Passe sempre `statuses`: sem ele o resultado é inconsistente, e deletadas só aparecem com `"deleted"` explícito.

Mais três leituras antes de desenhar: `get_message_campaign_priority_configuration` (se a prioridade entre contínuas está ligada e em que grupo a nova entraria; desligada com várias contínuas = o cliente pode receber duas jornadas no mesmo dia: avise e proponha a ordem, que se configura na interface), `get_business_utm_config` (UTM padrão por canal; `null` = os links saem sem rastreio, e os botões de email e a `url` de push precisam levar a UTM escrita) e, para a audiência do brief, `list_message_campaigns_by_audience` (outra campanha ativa já usa a mesma audiência = sobreposição).

4. **Campanha igual já existe** (mesmo nome, ou mesmo gatilho e peças): não crie outra. Mostre o grafo dela e pergunte se é para editar, clonar ou criar nova.

### 1.2 Desenhar o grafo antes de criar

Escreva o grafo em texto para o usuário aprovar, um nó por linha, com o nó de origem e o ramo. Parta da biblioteca (seção 3) e ajuste etapas, não a lógica.

Gatilho e agendamento:

| Pedido | `trigger` | `scheduling` | `audienceId` | `audienceEnrollmentMode` | Grafo |
|---|---|---|---|---|---|
| Status de pedido | `audience` (uma por status) | `continuous` | sim | `newMembersOnly` | 0 |
| Carrinho abandonado | `cart` | `continuous` | nenhum | — | 1 |
| Boas-vindas | `audience` (leads) | `continuous` | sim | `newMembersOnly` | 2 |
| Pós-compra | `audience` (status entregue, ou comprou) | `continuous` | sim | `newMembersOnly` | 3 |
| 2ª compra | `audience` (Novo) | `continuous` | sim | `newMembersOnly` | 3b |
| Navegou e não comprou | `audience` (navegou) | `continuous` | sim | `newMembersOnly` | 4 |
| Visitante anônimo (push) | `unauthenticatedDevice` | `continuous` | nenhum | — | 4 (variante) |
| Reativação contínua (quem cruza o limiar) | `audience` (Em risco) | `continuous` | sim | `newMembersOnly` | 5 |
| Reativação da base atual, uma vez | `audience` | `once` + `scheduledTime` | sim | `includeExistingMembers` | 5 |
| Promoção de data | `audience` (segmento) | `once` + `scheduledTime` | sim | `includeExistingMembers` | 6 |
| "Manda agora para a audiência X" | `audience` | `immediately` | sim | `includeExistingMembers` | 1 nó de canal |

Regras de desenho:

- **Não existe gatilho de status de pedido.** `trigger` aceita só `cart`, `audience` e `unauthenticatedDevice`. Status de pedido = uma campanha por status sobre uma audiência de status (`audiencias.md`, item 0). A latência entre o pedido mudar de status e o cliente entrar na audiência precisa ser medida na loja antes de prometer "na hora": pendência no checklist.
- **Primeiro nó** com `setAsInitialNode: true`. Em carrinho, o primeiro nó é uma espera: nunca envie no segundo em que o cliente ainda está comprando.
- **Saída antes de cada toque**: `customerCartIsOpen` (carrinho), `isCustomerPlacedOrder` (comprou desde que entrou), `hasOpenTicket` (não venda para quem está reclamando).
- **Canal condicionado ao dado**: `hasCustomerEmail` antes de email quando a audiência veio de WhatsApp ou da CDP; `isInBusinessHours` antes de todo WhatsApp e SMS (fora do horário, espere e envie depois; nunca de madrugada).
- **Tempos**: os da biblioteca (seção 3) são o padrão; o tipo de operação e o dado da loja mudam o quando, não a lógica (`estrategia.md`, seção 8.1). No desenho, cada espera diz de onde veio ("24 h, padrão", "dia 35, p25 da loja").
- **Esperas em segundos**: 1 h = 3600, 2 h = 7200, 4 h = 14400, 12 h = 43200, 24 h = 86400, 2 dias = 172800, 3 dias = 259200, 6 dias = 518400, 7 dias = 604800, 30 dias = 2592000.
- **Pressão de contato** (padrão Adstart, salvo regra do contexto, seção 5): email promocional até 2 por semana por cliente (1 para Campeões); WhatsApp 1 promocional por semana; intervalo de 7 dias entre promoções para a mesma audiência (Black Friday: 3); até 3 toques promocionais em 30 dias; 24 h entre toques (carrinho: 1 h no primeiro). Jornadas transacionais e pós-compra não contam no limite promocional.
- **Supressão** que a audiência não expressa: nó de decisão `filter: "audience"` com os filtros da lista de supressão, ramo `true` sai. O campo de envio dos filtros desse nó não está confirmado (seção 5); se o backend rejeitar, a supressão vai para a própria audiência ou para a interface, e entra como pendência.
- **A/B** (`abTestVariantsCount: 2 | 3`): só quando o brief tem duas peças para a mesma etapa. As edges das variantes não têm forma confirmada: crie, leia o grafo e ajuste com `update_message_campaign_edge`.
- **Tags** (`chatTagId` de `list_customer_tags`): marque quem comprou (ramo `true` de `isCustomerPlacedOrder`) e quem terminou sem comprar, para a análise de resultado e supressões futuras.
- **Jornadas por dado da CDP** (aniversário do filho ou do pet, troca de fase, reposição por consumo, data pessoal): entrada por audiência `source: "custom_object"` sobre o campo, `continuous` + `newMembersOnly`. A decisão `hasCustomObjectRecord` só depois de verificada. Personalização pelo nome da entidade é variável `cdp` configurada no editor da peça. Modelo em `catalogo-e-cdp.md`.

Nome da campanha: `{Loja} | {Jornada ou campanha} | {etapas ou data}`, com o código do cupom quando houver (campanha não tem campo de descrição no MCP). Ex.: `{Loja} | Carrinho abandonado | 1h email, 24h WhatsApp, 72h email`, `{Loja} | Dia das Mães | D-7, D-1, D0 | MAES10-MAI27`.

Exemplo de desenho mostrado antes de criar:

```
wait1 3600s (inicial) → dec1 customerCartIsOpen → [true] email1 EMAIL_CART_1 → wait2 82800s → dec2 customerCartIsOpen
  → [true] hours2 isInBusinessHours → [true] wa1 WA_CART_2 → wait3 172800s → dec3 customerCartIsOpen
  → [true] mail3 hasCustomerEmail → [true] email3 EMAIL_CART_3 | [false] hours3 → [true] sms1 SMS_CART_3
  ramos [false] de dec1, dec2, dec3: fim (comprou)
```

### 1.3 Criar

Um `execute` por campanha: rascunho, nós na ordem do desenho, `try/catch` por nó, parada no primeiro erro (para não criar nós órfãos) e `return` do mapa de ids com nome lógico. Corrigir depois exige esses ids.

```js
const ids = { email1: "EMAIL_ID", wa1: "WA_ID" };
const nodes = {}, edges = {}, errors = [];
const camp = await tools.call_tool({ capabilityId: "create_message_campaign_draft", input: { name: "{Loja} | Carrinho abandonado | 1h email, 24h WhatsApp, 72h email", scheduling: "continuous", trigger: "cart" } });
const messageCampaignId = camp.messageCampaign.id;
const add = async (key, input) => {
  try { const r = await tools.call_tool({ capabilityId: "add_message_campaign_flow_node", input: { messageCampaignId, ...input } });
    nodes[key] = r.nodeId; if (r.edgeId) edges[key] = r.edgeId; return r.nodeId; }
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
} catch (e) { /* registrado em errors */ }
return { messageCampaignId, nodes, edges, errors };
```

Com `errors`: leia o grafo, mostre o que foi criado e continue do último nó bom num segundo `execute`, passando `messageCampaignId` e os `nodeId` conhecidos. Nunca repita o `create_message_campaign_draft`. Depois do primeiro ramo de decisão, confira no grafo se a edge veio com `true`/`false` (seção 2.3).

### 1.4 Conferir e corrigir

```js
const g = await tools.call_tool({ capabilityId: "get_message_campaign_graph", input: { messageCampaignId: "CAMPAIGN_ID" } });
const kind = n => n.secondsToWait != null ? `wait ${n.secondsToWait}s` : n.booleanDecisionFilter ? `decision ${n.booleanDecisionFilter}` : n.emailTemplateId ? `email ${n.emailTemplateId}` : n.whatsappTemplateId ? `whatsapp ${n.whatsappTemplateId}` : n.smsTemplateId ? `sms ${n.smsTemplateId}` : n.pushNotificationTemplateId ? `push ${n.pushNotificationTemplateId}` : n.chatTagId ? `tag ${n.chatTagId}` : n.abTestVariantsCount ? `ab ${n.abTestVariantsCount}` : "?";
const c = g.campaign;
return {
  campaign: { id: c.id, name: c.name, status: c.status, trigger: c.trigger, scheduling: c.scheduling, audienceId: c.audienceId, enrollment: c.audienceEnrollmentMode, entryMode: c.entryMode, cooldown: [c.cooldownDurationValue, c.cooldownDurationUnit], scheduledTime: c.scheduledTime, initialNodeId: c.initialNodeId },
  nodes: (g.flowNodes || []).map(n => ({ id: n.id, kind: kind(n), metadata: n.metadata, errors: n.recentExecutionErrorGroups?.length || 0 })),
  edges: (g.edges || []).map(e => ({ from: e.fromNodeId, to: e.toNodeId, value: e.decisionEdgeValue, id: e.id })),
};
```

Confira: `initialNodeId` não nulo e igual ao primeiro nó; toda edge que sai de decisão tem `true` ou `false`, nunca `null` (decisão só com a edge `true` = no ramo "não" o cliente sai, deliberado); nenhum nó sem edge de entrada além do inicial; nós de canal com o template do brief; esperas somadas batem com o "quando" do brief. Mostre ao usuário em texto: `wait 3600s → decision customerCartIsOpen → [true] email X → ...`.

Correções (só com pedido ou dentro da montagem aprovada), relendo o grafo depois de cada uma:

```js
await tools.call_tool({ capabilityId: "update_message_campaign_flow_node", input: { flowNodeId: "NODE_ID", nodeOptions: { emailTemplateId: "NOVO_ID" } } }); // troca template, espera ou filtro; uma opção só
await tools.call_tool({ capabilityId: "update_message_campaign_edge", input: { edgeId: "EDGE_ID", edgeOptions: { decisionEdgeValue: false } } });     // ramo errado
await tools.call_tool({ capabilityId: "delete_message_campaign_flow_node_branch", input: { flowNodeIds: ["NODE_A", "NODE_B"] } });                  // remove nós e suas edges
await tools.call_tool({ capabilityId: "update_message_campaign", input: { messageCampaignId: "CAMPAIGN_ID", initialNodeId: "NODE_ID" } });          // nó inicial
```

`delete_message_campaign_flow_node_branch` remove só os nós listados: os de baixo ficam órfãos se não estiverem na lista, então liste o ramo inteiro.

### 1.4b Medir depois de ativar

Uma a duas semanas depois de o usuário ativar, `get_message_campaign_flow_node_impact` mostra quantas pessoas passaram por cada nó (`hasSimulatedTasks: true` = contagem com simulação, não leia como real). Entrada alta e 1º envio baixo = decisão ou espera cortando demais; ramo `true` de compra vazio = a jornada ainda não converteu ninguém. Junte com `message_campaign_metrics` para as taxas (`analises.md`, seção 3).

### 1.5 Entregar

```markdown
## Campanha: {Loja} | Carrinho abandonado | 1h email, 24h WhatsApp, 72h email · id cmp_xxx · status in-edition
Gatilho: cart · continuous · audiência: — (ou nome / id · 412 clientes · newMembersOnly)
Grafo:
  wait1 3600s (inicial) → dec1 customerCartIsOpen → [true] email1 tpl_x → wait2 82800s → ...
Registro: segmento, oferta, teto, prazo, cupom, supressões, quem aprovou.
Checklist pré-ativação (só o que está aberto):
- BLOQUEANTE: email tpl_x está em draft (publicar na interface)
- Aviso: cooldown, entryMode, UTM e domínio de envio se configuram na interface (UTM que vale hoje: `get_message_campaign_utm_context`)
- Aviso: supressão de opt-out não entrou no grafo; conferir na interface
Para ativar: revise as peças e ative a campanha na interface da Adstart (a skill não ativa).
Revisão do resultado: data combinada (analises.md).
```

O registro substitui o campo de descrição que a campanha não tem: segmento, oferta, teto, prazo, supressões e quem aprovou vão nessa entrega e na descrição do template de email (`email.md`).

### 1.6 Pausar, editar, clonar, apagar (só com pedido explícito); ativar é na interface

```js
await tools.call_tool({ capabilityId: "update_message_campaign", input: { messageCampaignId: "CAMPAIGN_ID", status: "paused" } });
await tools.call_tool({ capabilityId: "update_message_campaign", input: { messageCampaignId: "CAMPAIGN_ID", status: "deleted" } });
// status: "active" nunca: ativar é do usuário, na interface
```

- **Ativar**: nunca pela skill, mesmo com pedido. Pedido de ativar vira o checklist da seção 4: com bloqueante aberto (email em `draft`, WhatsApp não `approved`, audiência zerada), diga qual e quem resolve; sem bloqueante, diga que a campanha está pronta para o usuário ativar na interface.
- **Pausar**: confirme qual campanha (nome, id, status atual) antes de executar.
- **Editar campanha ativa**: prefira pausar, corrigir (seção 1.4), reler o grafo e devolver ao usuário para reativar na interface.
- **`scheduledTime`** de campanha `once` pode ser ajustado com `update_message_campaign` (UTC com `Z`). Nunca chame `update_message_campaign` sem nenhum campo: dispara "auto update".
- **Trocar audiência não é possível**: clone com a nova e, se o usuário pedir, `deleted` na antiga.

```js
const r = await tools.call_tool({ capabilityId: "duplicate_message_campaign", input: {
  messageCampaignId: "CAMPAIGN_ID", name: "{Loja} | Dia dos Pais | D-7 a D0", audienceId: "NOVA_AUD",
  trigger: "audience", scheduling: "once", scheduledTime: "2027-08-01T12:00:00.000Z", audienceEnrollmentMode: "includeExistingMembers" } });
return { cloneId: r.messageCampaignId };
```

O clone preserva nós, edges e templates: troque os que mudaram com `update_message_campaign_flow_node`. `audienceId: null` só quando o clone não deve ter audiência (ex.: virar `trigger: "cart"`). É também o jeito de reaproveitar a promoção da data anterior.

## 2. Contrato verificado

### 2.1 Campanha (`create_message_campaign_draft`)

| Campo | Obrigatório | Valores |
|---|---|---|
| `name` | sim | padrão da seção 1.2 |
| `scheduling` | sim | `immediately` (envia ao ativar), `continuous` (jornada), `once` (exige `scheduledTime`) |
| `trigger` | não | `cart`, `audience`, `unauthenticatedDevice` (o grafo mostra `orderStatusChanged`, mas a criação não aceita) |
| `audienceId` | na prática, com `trigger: "audience"` | id de `list_audiences` |
| `audienceEnrollmentMode` | não | `includeExistingMembers` (padrão; promoção) ou `newMembersOnly` (só quem entra depois da ativação) |
| `scheduledTime` | com `once` | ISO UTC com `Z` e milissegundos: `2026-05-03T12:00:00.000Z` = 09:00 de Brasília |

Saída: `messageCampaign.id`; nasce `in-edition` com `initialNodeId: null`. `entryMode` (`single` ou `multiple`), `cooldownDurationValue` + `cooldownDurationUnit`, `utmConfig` (da campanha ou por nó) e `priorityGroupId` aparecem no grafo, mas não são aceitos na criação nem em `update_message_campaign`: configure na interface.

### 2.2 Nós (`add_message_campaign_flow_node`)

Entrada: `messageCampaignId`, `nodeOptions` com **exatamente uma** opção, `fromNodeId`, `edgeOptions`, `setAsInitialNode`, `replaceInitialNode` (novo nó substitui o inicial). Saída: `{ nodeId, edgeId }`. Não existe campo `type`: o tipo é inferido da opção.

| `nodeOptions` | No grafo | Notas |
|---|---|---|
| `{ secondsToWait: 3600 }` | `waitConfig: { mode: "period", secondsToWait }` | espera |
| `{ filter: "customerCartIsOpen" }` | `booleanDecisionFilter` | decisão; também `isCustomerPlacedOrder`, `hasCustomerEmail`, `hasCustomerPlacedAnyOrder`, `hasOpenTicket`, `isInBusinessHours` |
| `{ filter: "audience" }` + filtros | `metadata`: AudienceFilters, ou `{ source: "custom_object", objectApiName, objectDefinitionId, filters }` | campo de envio não documentado (provável `nodeOptions.metadata`): verificar antes de usar |
| `{ filter: "hasCustomObjectRecord" }` + metadata | `metadata: { source: "custom_object_record", objectApiName, conditions: [[{ type: "field", source: "context", apiName: "email", operator: "equals", contextPath: "customer.email" }]] }` | `conditions`: AND externo, OR em cada array interno; verificar antes de usar |
| `{ emailTemplateId }` | `emailDomainId: null` | domínio de envio na interface |
| `{ whatsappTemplateId }` | — | só `templateStatus: "approved"` |
| `{ smsTemplateId }` / `{ pushNotificationTemplateId }` | — | sem status de aprovação |
| `{ chatTagId }` | — | id de `list_customer_tags` |
| `{ abTestVariantsCount: 2 }` | sem exemplo | 2 ou 3 variantes; verificar edges |
| `{ macro: { macroId, resultAlias, variableMappings } }` | sem exemplo | não há capability para listar macros: só com `macroId` dado pelo usuário |

Semântica das decisões (pelo nome): `isCustomerPlacedOrder` = fez pedido desde que entrou na campanha; `hasCustomerPlacedAnyOrder` = já comprou alguma vez; `customerCartIsOpen` = o carrinho que disparou ainda está aberto; `hasCustomerEmail` = tem email; `hasOpenTicket` = tem conversa de atendimento aberta; `isInBusinessHours` = dentro do horário comercial do business; `audience` = pertence aos filtros; `hasCustomObjectRecord` = existe registro na CDP que bate com o cliente.

### 2.3 Edges

Edge real: `{ id, fromNodeId, toNodeId, decisionEdgeValue: true | false | null }`. Sai de espera ou canal: `null`. Sai de decisão: `true` (sim) ou `false` (não). `edgeOptions` não tem forma documentada; a inferida é `{ decisionEdgeValue: true }` ou `{ decisionEdgeValue: false }`. Procedimento: crie o primeiro ramo, leia o grafo; se vier `null`, tente `update_message_campaign_edge` com a mesma forma; se o backend rejeitar as duas, mostre o erro e deixe o ramo para a interface, como pendência. Não invente variações.

## 3. Biblioteca de grafos

Cada linha é um nó: `chave: nodeOptions ← origem [ramo]`. Ids de peça, audiência e tag vêm do brief. Padrão em todos: saída antes de cada toque; WhatsApp e SMS atrás de `isInBusinessHours`.

**0. Status de pedido** (uma campanha por status: aguardando pagamento, aprovado, despachado, entregue, cancelado). Nenhuma oferta. Pergunte se a plataforma de e-commerce já manda o email transacional daquele status: se manda, a campanha cobre WhatsApp e conteúdo da marca, e o email fica de fora para não chegar em dobro.

```
Aprovado / Despachado / Entregue / Cancelado:
hours:  { filter: "isInBusinessHours" }        setAsInitialNode   (só se o toque é WhatsApp)
wa:     { whatsappTemplateId: WA_STATUS }      ← hours [true]
email:  { emailTemplateId: EMAIL_STATUS }      ← hours [false]    (ou inicial, quando só há email)
Aguardando pagamento (boleto / Pix):
email1: { emailTemplateId: EMAIL_PAG_1 }       setAsInitialNode   (link e prazo)
wait1:  { secondsToWait: 86400 }               ← email1
paid:   { filter: "isCustomerPlacedOrder" }    ← wait1            ([true] pagou: sai)
hours2: { filter: "isInBusinessHours" }        ← paid [false]
wa2:    { whatsappTemplateId: WA_PAG_2 }       ← hours2 [true]
email2: { emailTemplateId: EMAIL_PAG_2 }       ← hours2 [false]
```

Checklist próprio: valores de `status` confirmados por preview, latência medida com um pedido de teste, cooldown na interface para o cliente não reentrar a cada reagregação.

**1. Carrinho abandonado, 3 etapas** (`cart`, `continuous`, sem audiência). Email em 1 h, WhatsApp em 24 h, email em 72 h (sem email: SMS).

```
wait1:   { secondsToWait: 3600 }              setAsInitialNode
dec1:    { filter: "customerCartIsOpen" }     ← wait1
email1:  { emailTemplateId: EMAIL_CART_1 }    ← dec1 [true]
tagBuy1: { chatTagId: TAG_COMPROU }           ← dec1 [false]     (opcional)
wait2:   { secondsToWait: 82800 }             ← email1           (1h + 23h = 24h)
dec2:    { filter: "customerCartIsOpen" }     ← wait2
hours2:  { filter: "isInBusinessHours" }      ← dec2 [true]
wa1:     { whatsappTemplateId: WA_CART_2 }    ← hours2 [true]
waitH2:  { secondsToWait: 43200 }             ← hours2 [false]   (fora do horário: 12h)
wa1b:    { whatsappTemplateId: WA_CART_2 }    ← waitH2           (mesmo template, outro nó)
wait3:   { secondsToWait: 172800 }            ← wa1              (24h + 48h = 72h)
dec3:    { filter: "customerCartIsOpen" }     ← wait3
mail3:   { filter: "hasCustomerEmail" }       ← dec3 [true]
email3:  { emailTemplateId: EMAIL_CART_3 }    ← mail3 [true]     (objeção + incentivo aprovado)
hours3:  { filter: "isInBusinessHours" }      ← mail3 [false]
sms1:    { smsTemplateId: SMS_CART_3 }        ← hours3 [true]
```

Sem WhatsApp aprovado: `email2` no lugar de `wa1`, sem `isInBusinessHours`. Para separar carrinho de curioso: `hasCustomerPlacedAnyOrder` depois de `dec1`, ramo `false` para um email sem cupom. Email de carrinho precisa de `usesCartLink: true` (criado no editor) ou URL fixa do carrinho.

**2. Boas-vindas** (`audience` leads, `continuous`, `newMembersOnly`). Até 3 emails em 7 dias, saindo ao comprar.

```
email1: { emailTemplateId: EMAIL_WELCOME_1 }  setAsInitialNode   (promessa, prova, entrada; cupom se a captura prometeu)
wait1:  { secondsToWait: 172800 }             ← email1           (D2)
dec1:   { filter: "isCustomerPlacedOrder" }   ← wait1
tagBuy: { chatTagId: TAG_PRIMEIRA_COMPRA }    ← dec1 [true]
email2: { emailTemplateId: EMAIL_WELCOME_2 }  ← dec1 [false]     (prova social, objeções)
wait2:  { secondsToWait: 259200 }             ← email2           (D5)
dec2:   { filter: "isCustomerPlacedOrder" }   ← wait2
email3: { emailTemplateId: EMAIL_WELCOME_3 }  ← dec2 [false]     (incentivo, se a loja usa e não foi no E1; senão lembrete do cupom)
```

Push para quem tem app: segundo filho de `dec1 [false]` só se o grafo aceitar duas edges `false` da mesma decisão; senão, campanha própria.

**3. Pós-compra** (`audience` de status entregue, `continuous`, `newMembersOnly`; sem status de entrega confiável, audiência de quem comprou e espera inicial somando o prazo médio de entrega). Utilidade, nenhuma oferta.

```
wait1:  { secondsToWait: 86400 }              setAsInitialNode   (entrega + 1)
email1: { emailTemplateId: EMAIL_POS_1 }      ← wait1            (como usar, prazo, troca)
wait2:  { secondsToWait: 518400 }             ← email1           (entrega + 7; durável: 14 a 30 dias)
tk2:    { filter: "hasOpenTicket" }           ← wait2            ([true]: sai)
email2: { emailTemplateId: EMAIL_POS_2 }      ← tk2 [false]      (avaliação + 2 complementos leves)
```

WhatsApp de avaliação no lugar de `email2` para quem tem opt-in (atrás de `isInBusinessHours`). A venda segue no grafo 3b.

**3b. 2ª compra** (`audience` Novo, `continuous`, `newMembersOnly`). Esperas a partir de C e dos percentis da loja (padrão: p25 ou 0,5 × C; p50 ou C; 1,2 × C; 1,4 × C). Exemplo com C = 60 e a audiência admitindo o cliente 7 dias depois da compra (supressão de compra recente): desconte esses 7 dias da primeira espera.

```
wait1:  { secondsToWait: 1987200 }            setAsInitialNode   (dia 30 da compra)
dec1:   { filter: "isCustomerPlacedOrder" }   ← wait1
tag1:   { chatTagId: TAG_SEGUNDA_COMPRA }     ← dec1 [true]
email1: { emailTemplateId: EMAIL_2C_1 }       ← dec1 [false]     (complemento do que comprou)
wait2:  { secondsToWait: 2592000 }            ← email1           (dia 60)
dec2:   { filter: "isCustomerPlacedOrder" }   ← wait2
email2: { emailTemplateId: EMAIL_2C_2 }       ← dec2 [false]     (prova social, parcelamento)
wait3:  { secondsToWait: 1036800 }            ← email2           (dia 72)
dec3:   { filter: "isCustomerPlacedOrder" }   ← wait3
email3: { emailTemplateId: EMAIL_2C_3 }       ← dec3 [false]     (incentivo com prazo até 1,5 × C; teto 10% ou frete)
wait4:  { secondsToWait: 1036800 }            ← email3           (dia 84)
dec4:   { filter: "isCustomerPlacedOrder" }   ← wait4
hours4: { filter: "isInBusinessHours" }       ← dec4 [false]
wa4:    { whatsappTemplateId: WA_2C_4 }       ← hours4 [true]    (só engajados com opt-in)
```

Ramos `[true]` de `dec2`, `dec3` e `dec4`: tag e fim, como em `dec1`. Sem WhatsApp aprovado, o 4º toque sai do grafo (não vira mais um email).

**4. Navegação sem compra** (`audience` navegou, `continuous`, `newMembersOnly`). Como a audiência não tem janela de evento, só faz sentido com `newMembersOnly`: quem entra hoje navegou há pouco. Dois toques leves.

```
wait1:  { secondsToWait: 14400 }              setAsInitialNode   (4h)
dec1:   { filter: "isCustomerPlacedOrder" }   ← wait1
email1: { emailTemplateId: EMAIL_NAV_1 }      ← dec1 [false]     (o que viu, sem desconto)
wait2:  { secondsToWait: 172800 }             ← email1           (D2)
dec2:   { filter: "isCustomerPlacedOrder" }   ← wait2
push2:  { pushNotificationTemplateId: PUSH_NAV_2 } ← dec2 [false] (com app; sem app, email2)
```

Visitante anônimo não entra em audiência: campanha separada `unauthenticatedDevice` com um nó push.

**5. Reativação** (`audience` Em risco ou Hibernando, `continuous` + `newMembersOnly` para quem cruza o limiar; quem já estava, numa campanha `once` separada). Em risco: 3 toques em 30 dias, benefício médio com prazo; alto valor recebe WhatsApp pessoal.

```
sup0:   { filter: "audience", metadata: SUPRESSAO }  setAsInitialNode  (verificar; sem ele, supressão na audiência)
email1: { emailTemplateId: EMAIL_REAT_1 }     ← sup0 [false]     ("o que mudou"; [true] sai)
wait1:  { secondsToWait: 604800 }             ← email1           (D7)
dec1:   { filter: "isCustomerPlacedOrder" }   ← wait1
tag1:   { chatTagId: TAG_REATIVADO }          ← dec1 [true]
hours1: { filter: "isInBusinessHours" }       ← dec1 [false]
wa1:    { whatsappTemplateId: WA_REAT_2 }     ← hours1 [true]    (benefício com prazo de 7 dias)
wait2:  { secondsToWait: 604800 }             ← wa1              (D14)
dec2:   { filter: "isCustomerPlacedOrder" }   ← wait2
email3: { emailTemplateId: EMAIL_REAT_3 }     ← dec2 [false]     (última chamada)
```

Hibernando: `email1` (oferta única) → 7 dias → `dec1` → tag ou "última chance"; nada depois. Quem não responde vai para o sunset.

**6. Promoção de data** (`audience` do segmento com supressão de 7 dias, `once`, `scheduledTime` = D-7 às 09:00 de Brasília, `T12:00:00.000Z`, `includeExistingMembers`). Campeões não recebem cupom: fora da audiência ou excluídos por decisão `audience`.

```
email1: { emailTemplateId: EMAIL_PROMO_D7 }   setAsInitialNode   (abertura)
wait1:  { secondsToWait: 518400 }             ← email1           (D-1)
dec1:   { filter: "isCustomerPlacedOrder" }   ← wait1
tag1:   { chatTagId: TAG_COMPROU_PROMO }      ← dec1 [true]
email2: { emailTemplateId: EMAIL_PROMO_D1 }   ← dec1 [false]     (termina amanhã)
wait2:  { secondsToWait: 86400 }              ← email2           (D0)
dec2:   { filter: "isCustomerPlacedOrder" }   ← wait2
hours2: { filter: "isInBusinessHours" }       ← dec2 [false]
sms2:   { smsTemplateId: SMS_PROMO_D0 }       ← hours2 [true]    (última chamada; ou WhatsApp)
```

A/B de assunto: `ab1: { abTestVariantsCount: 2 }` inicial com `email1a` e `email1b` como filhos (verificar edges). Datas e T-menos em `calendario-e-ofertas.md`.

**Blocos reutilizáveis**

- Horário comercial: `isInBusinessHours` → `[true]` envia; `[false]` → espera 43200 → envia (outro nó, mesmo template).
- Saída por compra: espera → `isCustomerPlacedOrder` → `[true]` tag e fim; `[false]` próximo toque.
- Só quem tem email: `hasCustomerEmail` → `[true]` email; `[false]` WhatsApp ou SMS.
- Não vender durante atendimento: `hasOpenTicket` → `[true]` fim (ou espera 259200 e reavalia); `[false]` segue.
- Supressão: `filter: "audience"` → `[true]` fim; `[false]` segue (verificar envio).

## 4. Checklist pré-ativação

Mostre ao entregar a campanha e sempre que o usuário pedir para ativar, listando só os itens abertos, com o que falta e quem resolve (você pelo MCP, o usuário na interface). **B** = bloqueante: o usuário não deve ativar antes de resolver. Os demais são aviso. A ativação, em qualquer caso, é do usuário na interface.

Peças:
- **B** Todo email do grafo `published` (`list_email_templates`: `status`, `publishedAt`).
- **B** em `cart`: email com `usesCartLink: true` ou URL fixa do carrinho.
- **B** Todo WhatsApp `approved` (`get_whatsapp_template`).
- **B** SMS e push existem com o id do brief.
- **B** Peças dizem a mesma oferta, prazo e promessa do brief.
- Variáveis (`{{first_name}}`, `cdp`) e domínio de envio configurados na interface.

Audiência e gatilho (pelo grafo e `get_audience`):
- **B** `audienceId` = o do brief; `cart` sem audiência, `audience` com audiência.
- **B** `customersCount` acima de 0 e `READY` (em jornada `newMembersOnly`, 0 hoje é aceitável: avise).
- **B** `audienceEnrollmentMode`: `newMembersOnly` em jornada, `includeExistingMembers` em promoção.
- **B** `once` com `scheduledTime` em UTC com `Z` e no futuro.

Supressões e frequência:
- **B** em promoção: `notPurchasedDaysAgo "7"` nos filtros da audiência.
- **B** Decisão de saída antes de cada toque depois do primeiro.
- **B** Intervalos e limites da pressão de contato (seção 1.2), somando `secondsToWait`.
- Opt-out, bounce e reclamação: nó `audience` ligado ou supressão feita na interface.
- `hasOpenTicket` antes de oferta em pós-compra e reativação.
- Mesma audiência sem outra promoção ativa em 7 dias (`list_message_campaigns` com `statuses: ["active"]` e o mesmo `audienceId`).
- Campeões fora de campanha com cupom.
- `entryMode` e cooldown (ex.: 3 dias) na interface.

Horário e canal:
- **B** `isInBusinessHours` antes de todo WhatsApp e SMS.
- Horário comercial do business configurado (interface).
- Email de promoção agendado entre 8h e 20h de Brasília.
- `hasCustomerEmail` antes de email quando a audiência veio de WhatsApp ou da CDP.

Grafo:
- **B** `initialNodeId` não nulo e igual ao primeiro nó.
- **B** Nenhuma edge de decisão com `null`; nenhum nó órfão além do inicial.
- Ramos `false` ausentes são saídas deliberadas e estão no registro.
- `recentExecutionErrorGroups` vazio (campanha reativada); UTMs do brief na interface, conferidas com `get_message_campaign_utm_context` por nó de email.
- Prioridade: a campanha entrou no grupo certo de `get_message_campaign_priority_configuration` (ou o usuário decidiu deixar fora).

Registro e aprovação:
- **B** Entrega com id, grafo em texto, pendências; segmento, oferta, teto, prazo, supressões e quem aprovou registrados.
- **B** O usuário viu as peças na interface; quem ativa é ele, lá.
- Data de revisão do resultado combinada (`analises.md`).

## 5. Limitações verificadas do backend

- Sem gatilho de status de pedido; `orderStatusChanged` aparece no grafo, mas a criação não aceita.
- `edgeOptions` sem forma documentada; `{ decisionEdgeValue }` é inferido. Leia o grafo depois do primeiro ramo.
- Filtros dos nós `audience` e `hasCustomObjectRecord` ficam em `metadata` no grafo, mas o campo de entrada não está documentado.
- `macro` existe no schema, sem capability para listar macros.
- Nenhum A/B em campanha existente para copiar a forma das edges de variante.
- `entryMode`, cooldown e `utmConfig` não passam pelo MCP (a UTM se lê com `get_message_campaign_utm_context`, mas só se configura na interface); domínio de envio vem `null`.
- **App push não vira nó pelo MCP**: `nodeOptions` aceita `pushNotificationTemplateId` (web push), não template de app push. O template de app se cria pela skill; o nó, na interface.
- `chatTagId`: a skill usa ids de `list_customer_tags`; o nome sugere etiqueta de conversa (`list_thread_tags`). Leia o grafo de volta e confira qual etiqueta o nó mostra antes de usar em análise.
- Prioridade entre campanhas só se lê (`get_message_campaign_priority_configuration`); grupos e ordem são na interface.
- Publicar email e aprovar WhatsApp não passam pelo MCP; SMS e push não têm status.
- `{{cartLink}}` derruba a criação de email pelo MCP, mas email criado no editor pode ter `usesCartLink: true`: em `cart`, prefira esses.
- `update_message_campaign` não troca `audienceId` (use clone).

| Sintoma | Causa provável | Correção |
|---|---|---|
| `BACKEND_REJECTED` no nó de email | template em `draft` ou id errado | inventário; publicar na interface |
| `BACKEND_REJECTED` no nó de WhatsApp | não `approved` | `get_whatsapp_template`; esperar a Meta ou trocar |
| Nó sem `edgeId` | faltou `fromNodeId` | recriar com origem ou remover o órfão |
| Edge de decisão `null` | `edgeOptions` ausente ou errado | `update_message_campaign_edge`; se rejeitar, interface |
| "nodeOptions deve informar exatamente uma opção" | duas chaves (ex.: `filter` + `secondsToWait`) | um nó por opção |
| Ativa e não envia | `initialNodeId` nulo, audiência com 0, ou `newMembersOnly` sem entradas novas | `update_message_campaign` com `initialNodeId`; `get_audience`; rever enrollment |
| `BACKEND_UNAVAILABLE` no meio do lote | timeout | ler o grafo antes de repetir; nunca repetir o rascunho |
| `scheduledTime` rejeitado | sem `Z` ou sem milissegundos | `2026-05-03T12:00:00.000Z` |
