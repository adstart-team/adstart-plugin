---
name: adstart-journey-builder
description: 'Monta na Adstart, pelo MCP, a campanha multicanal como um grafo de nós - lê o mix de canal por etapa do message brief com os ids de peças (email, WhatsApp, SMS, push) e de audiências, cria o rascunho (`create_message_campaign_draft`) e os nós com `add_message_campaign_flow_node` (canais, esperas, decisões por filtro, A/B, tags), confere com `get_message_campaign_graph`, corrige, clona com `duplicate_message_campaign` e entrega o checklist pré-ativação. Use sempre que o usuário pedir para criar, montar, configurar, ligar ou "subir" uma campanha, jornada, fluxo, automação, régua, sequência ou disparo na Adstart (carrinho abandonado, boas-vindas, pós-compra, navegação, reativação, promoção de calendário), mesmo que ele diga só "manda esse email para a audiência X" ou "liga o WhatsApp 24 h depois". Cria só com pedido explícito, sempre como rascunho, e nunca ativa sem pedido explícito. A peça de cada canal é das skills de template (email, WhatsApp, SMS, push); a audiência, da adstart-audience-builder.'
---

# Campanha multicanal na Adstart (adstart-journey-builder)

Na Adstart uma campanha não é "um email": é um grafo em que cada nó envia por um canal, espera, decide ou marca uma tag, e cada aresta diz para onde o cliente vai. Esta skill é a **dona desse grafo**. Ela não escreve peça (isso é das skills de canal) nem cria audiência (adstart-audience-builder): ela liga ids que já existem na ordem que a estratégia decidiu, com as esperas e decisões certas, e entrega uma campanha em rascunho que o usuário revisa na interface antes de ativar.

Três coisas separam uma jornada boa de uma que incomoda o cliente: **decidir antes de cada toque** (comprou? carrinho ainda aberto? tem email? é horário comercial?), **esperar o tempo certo** entre toques, e **sair do fluxo** assim que o objetivo foi atingido. O grafo precisa expressar as três; um fluxo linear de três emails sem decisão manda "seu carrinho está esperando" para quem já pagou.

Camada "produzir": executa actions **só com pedido explícito** ("monta", "cria", "pode subir"). Rascunho sempre; `update_message_campaign` com `status: "active"` só se o usuário pedir, por escrito, depois do checklist.

## Antes de começar

Leia uma vez por sessão (caminhos relativos a esta pasta):

- `../../shared/message-brief.md`: a entrada. A tabela "Mix de canal por etapa" (etapa, quando, canal, condição, id da peça) é o que você transforma em nós; "Segmento e audiência" traz `audienceId` e supressões; "Rastreamento" traz as UTMs.
- `../../shared/politica-de-oferta.md`, seção "Pressão de contato": limites por canal e intervalo mínimo entre promoções; é o que define as esperas e o cooldown.
- `../../shared/mcp-fontes.md`: datas UTC com `Z` (`scheduledTime`), projeção do `return`.

Depois, `references/mcp-workflow.md` (contrato verificado de campanha, nós e edges, com o que ficou sem confirmação), `references/biblioteca-de-grafos.md` (seis grafos prontos como sequência de chamadas) e `references/checklist-pre-ativacao.md`.

## Fluxo

### 1. Business, brief e inventário

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Guarde `businessId`, `name` e `slug`.
2. Leia o brief. Para cada linha do mix de canal, confirme que existe id de peça. Para cada linha sem id, pare e aponte a skill de canal (não crie um nó "para preencher depois": nó sem template é erro na ativação). Para a audiência, exija o id do brief ou de `list_audiences`.
3. Inventário numa chamada só (código na referência, seção 1): `list_message_campaigns` com `statuses` explícitos e `campaignName` para achar campanha igual ou parecida; `list_email_templates` projetado para o `status` (`published`/`draft`) e `usesCartLink` de cada email do brief; `list_whatsapp_templates` para `templateStatus`; `list_sms_templates` e `list_push_templates` para confirmar que os ids existem; `get_audience` para `customersCount` e `aggregationStatus`.
4. Se já existe campanha com o mesmo nome ou o mesmo gatilho e peças, não crie outra: mostre o grafo dela (`get_message_campaign_graph`) e pergunte se é para editar, clonar ou criar nova.

### 2. Desenhar o grafo antes de criar

Escreva o grafo em texto para o usuário aprovar: um nó por linha, com `fromNodeId` lógico e ramo. Parta de `references/biblioteca-de-grafos.md` e ajuste. Regras de desenho:

- **Jornadas por dado da CDP** (troca de fase, aniversário do filho ou do pet, validade da receita, reposição por consumo, data pessoal do presenteado): a entrada é uma audiência `source: custom_object` criada pelo `adstart-audience-builder` sobre o campo (ex.: `crianca.nascimento_mes_ano` na faixa), `continuous` + `newMembersOnly`; a decisão `hasCustomObjectRecord` só depois de verificada (`references/mcp-workflow.md`). Personalização pelo nome da entidade é variável `cdp` na peça, configurada no editor.
- **Não existe gatilho de status de pedido** (`trigger` aceita só `cart`, `audience` e `unauthenticatedDevice`, verificado em 10 nov 2026): status de pedido é uma campanha por status sobre uma audiência de status (grafo 0), e a latência entre o pedido mudar de status e o cliente entrar na audiência deve ser conferida na loja antes de prometer "na hora"; registre como pendência no checklist.
- **Gatilho e agendamento**: `trigger: "cart"` + `scheduling: "continuous"` para carrinho (sem `audienceId`); `trigger: "audience"` + `audienceId` + `scheduling: "continuous"` + `audienceEnrollmentMode: "newMembersOnly"` para jornadas (boas-vindas, pós-compra, reativação contínua); `trigger: "audience"` + `scheduling: "once"` + `scheduledTime` (UTC com `Z`) + `includeExistingMembers` para promoções de calendário; `trigger: "unauthenticatedDevice"` para push a visitantes anônimos.
- **Primeiro nó** com `setAsInitialNode: true`. Em carrinho, o primeiro nó é uma espera (nunca envie no segundo em que o cliente ainda está comprando).
- **Antes de cada toque**, uma decisão que sai do fluxo quando o objetivo foi atingido: `customerCartIsOpen` (carrinho), `isCustomerPlacedOrder` (comprou desde que entrou), `hasOpenTicket` (não venda para quem está reclamando).
- **Canal condicionado ao dado**: `hasCustomerEmail` antes de email quando a audiência veio de WhatsApp/CDP; `isInBusinessHours` antes de WhatsApp e SMS (fora do horário, espere e envie depois, nunca envie de madrugada).
- **Esperas** em segundos: 1 h = 3600, 12 h = 43200, 24 h = 86400, 3 dias = 259200, 7 dias = 604800. Respeite a pressão de contato da política de oferta.
- **Supressão** que a audiência não expressou: nó de decisão `filter: "audience"` com os filtros da lista de supressão (ramo `true` sai do fluxo). O shape de `metadata` desse nó via `add_message_campaign_flow_node` não foi confirmado (ver referência); se o backend rejeitar, a supressão vai para a própria audiência ou para a interface, e você registra na `description`.
- **A/B** (`abTestVariantsCount: 2 | 3`): só quando o brief tem duas peças para a mesma etapa; as edges das variantes não têm shape confirmado, então crie, leia o grafo e ajuste com `update_message_campaign_edge`.
- **Tags** (`chatTagId` de `list_customer_tags`): marque quem comprou (ramo `true` de `isCustomerPlacedOrder`) e quem terminou sem comprar, para o review e para supressões futuras.

Qual gatilho e agendamento para cada pedido:

| Pedido do usuário / linha do brief | `trigger` | `scheduling` | `audienceId` | `audienceEnrollmentMode` | Grafo da biblioteca |
|---|---|---|---|---|---|
| Status de pedido (aguardando pagamento, aprovado, despachado, entregue, cancelado) | `audience` (uma audiência por status: relação `orders` com `status` + `date inLast 2 days`) | `continuous` | sim, uma por campanha | `newMembersOnly` | 0 |
| Carrinho abandonado | `cart` | `continuous` | nenhum | — | 1 |
| Boas-vindas a quem se cadastrar | `audience` (leads) | `continuous` | sim | `newMembersOnly` | 2 |
| Pós-compra / 2ª compra | `audience` (Novo) | `continuous` | sim | `newMembersOnly` | 3 |
| Navegou e não comprou | `audience` (navegou) | `continuous` | sim | `newMembersOnly` | 4 |
| Visitante anônimo (push) | `unauthenticatedDevice` | `continuous` | nenhum | — | 4 (variante) |
| Reativação contínua (quem cruza o limiar) | `audience` (Em risco) | `continuous` | sim | `newMembersOnly` | 5 |
| Reativação da base atual (uma vez) | `audience` | `once` + `scheduledTime` | sim | `includeExistingMembers` | 5 |
| Promoção de calendário | `audience` (segmento) | `once` + `scheduledTime` | sim | `includeExistingMembers` | 6 |
| "Manda agora para a audiência X" | `audience` | `immediately` | sim | `includeExistingMembers` | 1 nó de canal |

Exemplo de desenho que você mostra antes de criar (carrinho, 3 etapas):

```
wait1 3600s (inicial) → dec1 customerCartIsOpen → [true] email1 EMAIL_CART_1 → wait2 82800s → dec2 customerCartIsOpen
  → [true] hours2 isInBusinessHours → [true] wa1 WA_CART_2 → wait3 86400s → dec3 customerCartIsOpen → [true] hours3 → [true] sms1 SMS_CART_3
  ramos [false] de dec1/dec2/dec3: fim (comprou)
```

Nome da campanha: `<Loja> | <Jornada ou campanha> | <etapas ou data>` (ex.: `Casa Verde | Carrinho abandonado | 1h email, 24h WhatsApp, 48h SMS`, `Casa Verde | Dia das Mães | D-7, D-1 lembrete, D0 última chamada`).

### 3. Criar

1. `create_message_campaign_draft`. Guarde `messageCampaign.id`.
2. Nós na ordem do desenho, cada `add_message_campaign_flow_node` com `fromNodeId` do nó anterior e, nos ramos de decisão, `edgeOptions` com o valor do ramo. Guarde todo `nodeId` e `edgeId` num mapa com o nome lógico (`wait1`, `dec1`, `email1`), porque corrigir depois exige esses ids.
3. Faça tudo num único `execute` por campanha, com `try/catch` por nó e `return` do mapa `{ campaignId, nodes, edges, errors }`. Se um nó falhar, não repita a chamada inteira: leia o grafo e continue de onde parou.
4. Registre em `description`-equivalente: o MCP não tem `description` de campanha, então o registro (segmento, oferta, teto, prazo, supressões, quem aprovou, pendências) vai no brief e, quando couber, no nome.

### 4. Conferir e corrigir

`get_message_campaign_graph` e compare com o desenho: `initialNodeId` aponta para o primeiro nó; cada decisão tem edge com `decisionEdgeValue: true` e `false` (ou `false` deliberadamente ausente, que significa "sai do fluxo"); nenhuma edge de decisão com `decisionEdgeValue: null`; nós de canal com o `*TemplateId` certo; esperas com `waitConfig.secondsToWait` certo. Mostre o grafo ao usuário em texto (nó → nó, com ramo).

Correções: `update_message_campaign_flow_node` (troca template, espera ou filtro de um nó; `nodeOptions` com exatamente uma opção), `update_message_campaign_edge` (ramo errado: `edgeOptions` novo), `delete_message_campaign_flow_node_branch` (remove nós e suas edges; use para refazer um ramo inteiro), `update_message_campaign` com `initialNodeId` (nó inicial errado). Trocar a audiência de uma campanha existente **não é possível**: `duplicate_message_campaign` com o novo `audienceId` (e `name` novo), depois `status: "deleted"` na antiga só se o usuário pedir.

### 5. Entregar

Relate neste formato e escreva o mesmo bloco no brief (seção "Mix de canal por etapa", abaixo da tabela):

```markdown
## Campanha: <nome> · id <messageCampaignId> · status in-edition
Gatilho: cart · continuous · audiência: — (ou <nome / id> · 412 clientes · newMembersOnly)
Grafo:
  wait1 3600s (inicial) → dec1 customerCartIsOpen → [true] email1 <id> → wait2 82800s → ...
Checklist pré-ativação (só o que está aberto):
- BLOQUEANTE: email <id> está em draft (publicar na interface)
- Aviso: cooldown/entryMode e domínio de envio se configuram na interface
- Aviso: supressão de opt-out não entrou no grafo (shape do nó `audience` não confirmado); conferir na interface
Para ativar: me peça depois de revisar as peças na interface.
```

O checklist completo está em `references/checklist-pre-ativacao.md`: o que você confirma pelo MCP (email `published`, WhatsApp `approved`, `customersCount > 0` e `READY`, supressões no filtro, `isInBusinessHours` antes de WhatsApp/SMS, intervalos) e o que só se confere na interface (cooldown e `entryMode`, UTM, domínio de envio, preview das peças).

Só com o pedido explícito de ativar: `update_message_campaign` com `status: "active"`, e só se nenhum item bloqueante do checklist estiver aberto (email em `draft`, WhatsApp não `approved`, audiência zerada).

## Limitações verificadas (backend, 16 out 2026)

- Edges reais têm `{ fromNodeId, toNodeId, decisionEdgeValue: true | false | null }`. O schema de `edgeOptions` não descreve o shape; `{ decisionEdgeValue: true }` é a forma inferida do grafo e **não foi executada** nesta versão. Depois do primeiro ramo, leia o grafo; se vier `null`, corrija com `update_message_campaign_edge`.
- `nodeOptions.filter: "audience"` e `"hasCustomObjectRecord"` guardam `metadata` no nó (shape na referência), mas o campo de entrada para enviá-lo pelo MCP não está documentado no schema. Trate como "verificar antes de usar".
- `nodeOptions.macro` (`{ macroId, resultAlias?, variableMappings? }`) existe no schema, mas não há capability para listar macros: não use sem o usuário fornecer o `macroId`.
- Nenhum A/B em campanha existente para copiar o shape das edges de variante.
- `entryMode` (single/multiple), `cooldownDurationValue/Unit` e `utmConfig` aparecem no grafo mas não são aceitos por `create_message_campaign_draft` nem `update_message_campaign`: configure na interface e registre no checklist.
- Publicar email e aprovar WhatsApp não passam pelo MCP: `list_email_templates` mostra `status` e `publishedAt`; `get_whatsapp_template` mostra `templateStatus` (`approved`, `rejected`, `pendingDeletion`, `pending`). SMS e push não têm status.
- `{{cartLink}}` derruba a criação de email, mas um email criado no editor pode ter `usesCartLink: true`; em campanha `trigger: "cart"` prefira esses.
- `list_message_campaigns` sem `statuses` é inconsistente; passe `statuses` sempre. Deletadas só com `"deleted"` explícito.

## Referências

- `references/mcp-workflow.md`: contrato de campanha, nós e edges (shapes reais lidos do grafo), código de inventário, criação em lote, leitura, correção, clone e ativação, erros comuns.
- `references/biblioteca-de-grafos.md`: carrinho 3 etapas multicanal, boas-vindas, pós-compra, navegação, reativação, promoção de calendário com lembrete e última chamada.
- `references/checklist-pre-ativacao.md`: o que confirmar pelo MCP e na interface antes de ativar.
- `evals/evals.json`: prompts de teste.
