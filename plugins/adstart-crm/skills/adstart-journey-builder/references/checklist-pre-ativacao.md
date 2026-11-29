# Checklist pré-ativação

Preencha e mostre ao usuário antes de qualquer `update_message_campaign` com `status: "active"`. "MCP" = você confirma pela chamada indicada; "Interface" = só o usuário confere na Adstart. Um item **bloqueante** aberto impede a ativação mesmo com pedido; os demais viram aviso.

## Peças

| Item | Como confirmar | Bloqueante |
|---|---|---|
| Todo email do grafo está `status: "published"` | MCP: `list_email_templates` projetado (`id`, `status`, `publishedAt`) | sim |
| Email de carrinho tem link do carrinho (`usesCartLink: true` ou URL fixa registrada na description) | MCP: `list_email_templates`; description do template | sim em `trigger: "cart"` |
| Todo WhatsApp do grafo está `templateStatus: "approved"` | MCP: `get_whatsapp_template` por id | sim |
| SMS e push existem com o id do brief | MCP: `list_sms_templates`, `list_push_templates` | sim |
| Peças dizem a mesma oferta, prazo e promessa do brief | ler assunto/body no inventário | sim |
| Variáveis (`{{first_name}}`, cdp) configuradas no editor | Interface | aviso |
| Domínio de envio do email escolhido | Interface (`emailDomainId` vem `null` pelo MCP) | aviso |

## Audiência e gatilho

| Item | Como confirmar | Bloqueante |
|---|---|---|
| `audienceId` da campanha = o do brief | MCP: `get_message_campaign_graph` → `campaign.audienceId` | sim |
| `customersCount > 0` e `aggregationStatus: "READY"` | MCP: `get_audience` | sim (exceto `newMembersOnly` em jornada, onde 0 hoje é aceitável: avise) |
| `audienceEnrollmentMode` certo: `newMembersOnly` para jornada, `includeExistingMembers` para promoção | MCP: grafo | sim |
| `trigger: "cart"` sem audiência; `trigger: "audience"` com audiência | MCP: grafo | sim |
| `scheduling: "once"` com `scheduledTime` em UTC com `Z` e no futuro | MCP: grafo | sim |

## Supressões e frequência

| Item | Como confirmar | Bloqueante |
|---|---|---|
| "Comprou nos últimos 7 dias" fora da audiência promocional (`notPurchasedDaysAgo "7"`) | MCP: `get_audience` → `filters` | sim em promoção |
| Sem opt-in, bounce, reclamação: audiência de supressão ligada (nó `audience`) ou supressão registrada como feita na interface | MCP: grafo (`metadata` do nó) ou brief | aviso |
| Decisão de saída (`isCustomerPlacedOrder` / `customerCartIsOpen`) antes de cada toque após o primeiro | MCP: grafo | sim |
| `hasOpenTicket` antes de oferta em pós-compra/reativação | MCP: grafo | aviso |
| Intervalo entre toques ≥ 24 h (carrinho: ≥ 1 h no primeiro) e ≤ 3 toques promocionais em 30 dias | MCP: somar `secondsToWait` | sim |
| Mesma audiência não recebe outra promoção em 7 dias (`list_message_campaigns` `statuses: ["active"]` com o mesmo `audienceId`) | MCP | aviso |
| Campeões fora de campanha com cupom (audiência ou exclusão) | brief + `get_audience` | aviso |
| `entryMode` e cooldown (ex.: 3 dias) configurados | Interface | aviso |

## Horário e canal

| Item | Como confirmar | Bloqueante |
|---|---|---|
| `isInBusinessHours` antes de todo WhatsApp e SMS | MCP: grafo | sim |
| Horário comercial do business configurado | Interface | aviso |
| Email de promoção agendado entre 8h e 20h de Brasília | `scheduledTime` em UTC-3 | aviso |
| `hasCustomerEmail` antes de email quando a audiência veio de WhatsApp/CDP | MCP: grafo | aviso |

## Grafo

| Item | Como confirmar | Bloqueante |
|---|---|---|
| `initialNodeId` não nulo e igual ao primeiro nó do desenho | MCP: grafo | sim |
| Toda edge que sai de decisão tem `decisionEdgeValue` `true` ou `false` (nunca `null`) | MCP: grafo | sim |
| Nenhum nó órfão (sem edge de entrada) além do inicial | MCP: grafo | sim |
| Ramos `false` ausentes são saídas deliberadas, documentadas no brief | brief | aviso |
| `recentExecutionErrorGroups` vazio em todos os nós (campanha reativada) | MCP: grafo | aviso |
| UTMs do brief aplicadas (`utmConfig` da campanha ou dos nós) | Interface | aviso |

## Registro e aprovação

| Item | Como confirmar | Bloqueante |
|---|---|---|
| Brief atualizado com id da campanha, grafo em texto, pendências | arquivo | sim |
| Segmento, oferta, teto, prazo, supressões e quem aprovou registrados (brief; description dos templates) | arquivo | sim |
| Data do review marcada (`adstart-campaign-review`) | brief | aviso |
| Pedido explícito de ativar, por escrito, depois de o usuário ver as peças na interface | conversa | sim |

Formato de entrega: liste só os itens abertos, com o que falta e quem resolve (você pelo MCP, o usuário na interface, outra skill). Checklist sem item bloqueante aberto + pedido explícito = pode ativar.
