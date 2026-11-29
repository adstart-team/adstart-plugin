# Biblioteca de grafos

Seis jornadas que toda loja precisa, como sequência de chamadas de `add_message_campaign_flow_node`. Cada linha é um nó: `chave: nodeOptions ← de <chave> [ramo]`. Os ids de peça (`EMAIL_*`, `WA_*`, `SMS_*`, `PUSH_*`), audiência e tag vêm do brief. Esperas em segundos. `edgeOptions: { decisionEdgeValue }` é o shape inferido, marcado **[verificar]** em `references/mcp-workflow.md` seção 4: depois do primeiro ramo, leia o grafo.

Padrão em todas: a decisão que sai do fluxo vem **antes** de cada toque; WhatsApp e SMS passam por `isInBusinessHours`; esperas respeitam `shared/politica-de-oferta.md` (pressão de contato). Troque etapas, não a lógica.

## Sumário

0. Status de pedido (cinco campanhas de um toque)
1. Carrinho abandonado, 3 etapas multicanal
2. Boas-vindas (lead → 1ª compra)
3. Pós-compra (Novo → 2ª compra)
4. Navegação sem compra
5. Reativação (Em risco e Hibernando)
6. Promoção de calendário com lembrete e última chamada
7. Blocos reutilizáveis

## 0. Status de pedido (cinco campanhas de um toque)

Não há gatilho de status de pedido no MCP. Cada status é uma campanha `trigger: "audience"`, `continuous`, `newMembersOnly`, sobre uma audiência `<Loja> | Status | <status>` criada pelo `adstart-audience-builder` com a relação `orders` (`status` igual ao valor da loja + `date inLast 2 days`; os valores vêm da coluna `status` do CSV de pedidos do dossiê ou de um preview por valor). Nenhuma oferta em nenhum status. WhatsApp onde há opt-in, email sempre; a peça de cada status vem das skills de canal com o brief `brief-<slug>-status-<status>.md`.

```
Aprovado / Despachado / Entregue / Cancelado (um grafo por status):
hours:   { filter: "isInBusinessHours" }         setAsInitialNode: true   (só quando o toque é WhatsApp)
wa:      { whatsappTemplateId: WA_STATUS_X }     ← hours [true]
email:   { emailTemplateId: EMAIL_STATUS_X }     ← hours [false]          (ou nó inicial, quando só há email)

Aguardando pagamento (boleto / Pix):
email1:  { emailTemplateId: EMAIL_PAG_1 }        setAsInitialNode: true   (link e prazo de pagamento)
wait1:   { secondsToWait: 86400 }                ← email1                 (D+1)
paid:    { filter: "isCustomerPlacedOrder" }     ← wait1                  (pagou = pedido aprovado desde a entrada)
hours2:  { filter: "isInBusinessHours" }         ← paid [false]
wa2:     { whatsappTemplateId: WA_PAG_2 }        ← hours2 [true]          (lembrete; ramo true de paid: sai)
email2:  { emailTemplateId: EMAIL_PAG_2 }        ← hours2 [false]
```

Antes de criar, pergunte (ou leia do brief) se a plataforma de e-commerce já envia o email transacional daquele status: se envia, a campanha da Adstart cobre o WhatsApp e o conteúdo da marca, e o email fica de fora para não chegar em dobro. No checklist pré-ativação: valores de `status` confirmados por preview, latência da audiência medida com um pedido de teste, cooldown na interface para o cliente não reentrar a cada reagregação.

## 1. Carrinho abandonado, 3 etapas multicanal

Campanha: `scheduling: "continuous"`, `trigger: "cart"`, sem audiência. Email em 1 h (carrinho aberto), WhatsApp em 24 h (ainda aberto, horário comercial), SMS em 48 h (última chamada). Tag em quem comprou.

```
wait1:   { secondsToWait: 3600 }                 setAsInitialNode: true
dec1:    { filter: "customerCartIsOpen" }        ← wait1
email1:  { emailTemplateId: EMAIL_CART_1 }       ← dec1 [true]
tagBuy1: { chatTagId: TAG_COMPROU }              ← dec1 [false]        (opcional)
wait2:   { secondsToWait: 82800 }                ← email1              (1h + 23h = 24h)
dec2:    { filter: "customerCartIsOpen" }        ← wait2
hours2:  { filter: "isInBusinessHours" }         ← dec2 [true]
wa1:     { whatsappTemplateId: WA_CART_2 }       ← hours2 [true]
waitH2:  { secondsToWait: 43200 }                ← hours2 [false]      (fora do horário: espera 12h)
wa1b:    { whatsappTemplateId: WA_CART_2 }       ← waitH2              (mesmo template, segundo nó)
wait3:   { secondsToWait: 86400 }                ← wa1                 (48h)
dec3:    { filter: "customerCartIsOpen" }        ← wait3
hours3:  { filter: "isInBusinessHours" }         ← dec3 [true]
sms1:    { smsTemplateId: SMS_CART_3 }           ← hours3 [true]
```

Variações: sem WhatsApp aprovado, troque `wa1` por `email2` (sem `isInBusinessHours`). Para pular quem nunca comprou (carrinho de curioso), acrescente `{ filter: "hasCustomerPlacedAnyOrder" }` depois de `dec1` e mande o ramo `false` para um email sem cupom. Emails de carrinho devem ter `usesCartLink: true` (criados no editor) ou a URL fixa do carrinho.

## 2. Boas-vindas (lead → 1ª compra)

Campanha: `trigger: "audience"`, `audienceId: AUD_LEADS` (`neverPurchased`), `scheduling: "continuous"`, `audienceEnrollmentMode: "newMembersOnly"` (só quem se cadastra a partir da ativação). Três emails em 7 dias no máximo (política de oferta), saindo do fluxo ao comprar.

```
email1:  { emailTemplateId: EMAIL_WELCOME_1 }    setAsInitialNode: true   (promessa da marca, best-sellers)
wait1:   { secondsToWait: 172800 }               ← email1                 (D2)
dec1:    { filter: "isCustomerPlacedOrder" }     ← wait1
tagBuy:  { chatTagId: TAG_PRIMEIRA_COMPRA }      ← dec1 [true]
email2:  { emailTemplateId: EMAIL_WELCOME_2 }    ← dec1 [false]           (prova social, objeções)
wait2:   { secondsToWait: 259200 }               ← email2                 (D5)
dec2:    { filter: "isCustomerPlacedOrder" }     ← wait2
email3:  { emailTemplateId: EMAIL_WELCOME_3 }    ← dec2 [false]           (cupom de 1ª compra, se a loja trabalha com isso)
```

Com push para quem tem app: `{ filter: "hasCustomerEmail" }` não se aplica; use um nó push em paralelo ao `email2` (`← dec1 [false]`, segundo filho do mesmo ramo) só se o grafo aceitar duas edges `false` da mesma decisão; caso contrário, push em campanha própria com `trigger: "unauthenticatedDevice"`.

## 3. Pós-compra (Novo → 2ª compra)

Campanha: `trigger: "audience"`, `audienceId: AUD_NOVO` (exatamente 1 pedido, comprou há até 7 dias; ou a audiência de 2ª compra 8-1,5C d), `continuous`, `newMembersOnly`. Utilidade antes de oferta: D1 "como usar", D7 pedido de avaliação, D(1,5×C − 10) complemento com incentivo pequeno. Não vende para quem está com atendimento aberto.

```
wait1:   { secondsToWait: 86400 }                setAsInitialNode: true   (D1)
email1:  { emailTemplateId: EMAIL_POS_1 }        ← wait1                  (como usar, prazo, troca)
wait2:   { secondsToWait: 518400 }               ← email1                 (D7)
tk2:     { filter: "hasOpenTicket" }             ← wait2
email2:  { emailTemplateId: EMAIL_POS_2 }        ← tk2 [false]            (avaliação; ramo true: sai)
wait3:   { secondsToWait: 2592000 }              ← email2                 (D37; ajuste para 1,5×C − 10)
dec3:    { filter: "isCustomerPlacedOrder" }     ← wait3
tag3:    { chatTagId: TAG_SEGUNDA_COMPRA }       ← dec3 [true]
hours3:  { filter: "isInBusinessHours" }         ← dec3 [false]
wa3:     { whatsappTemplateId: WA_POS_3 }        ← hours3 [true]          (complemento + incentivo; teto 10% ou frete)
```

Se a loja não tem WhatsApp aprovado, `email3` no lugar de `hours3`+`wa3`.

## 4. Navegação sem compra

Campanha: `trigger: "audience"`, `audienceId: AUD_NAVEGOU` (`category_viewed`/`product_viewed` + `notPurchasedDaysAgo 7`), `continuous`, `newMembersOnly`. Como a audiência não tem janela de evento (limitação verificada), a jornada só faz sentido com `newMembersOnly`: quem entra na audiência hoje é quem navegou recentemente. Dois toques, leves.

```
wait1:   { secondsToWait: 7200 }                 setAsInitialNode: true   (2h)
dec1:    { filter: "isCustomerPlacedOrder" }     ← wait1
email1:  { emailTemplateId: EMAIL_NAV_1 }        ← dec1 [false]           (a categoria vista, sem desconto)
wait2:   { secondsToWait: 172800 }               ← email1                 (D2)
dec2:    { filter: "isCustomerPlacedOrder" }     ← wait2
push2:   { pushNotificationTemplateId: PUSH_NAV_2 } ← dec2 [false]        (quem tem app; sem app, email2)
```

Visitantes anônimos (sem cadastro) não entram em audiência: para eles, campanha separada com `trigger: "unauthenticatedDevice"` e um nó push.

## 5. Reativação (Em risco e Hibernando)

Campanha: `trigger: "audience"`, `audienceId: AUD_EM_RISCO` (ou `AUD_HIBERNANDO`), `continuous`, `newMembersOnly` (quem cruza o limiar entra; quem já estava, numa campanha `once` separada). Em risco: 3 toques em 30 dias, benefício médio com prazo; alto valor recebe WhatsApp pessoal. Hibernando: 1 oferta forte, depois sunset (sem mais nós).

```
sup0:    { filter: "audience", metadata: <filtros da AUD_SUPRESSAO> }  setAsInitialNode: true  [verificar shape; sem ele, supressão na audiência]
email1:  { emailTemplateId: EMAIL_REAT_1 }       ← sup0 [false]           ("o que mudou"; ramo true sai)
wait1:   { secondsToWait: 604800 }               ← email1                 (D7)
dec1:    { filter: "isCustomerPlacedOrder" }     ← wait1
tag1:    { chatTagId: TAG_REATIVADO }            ← dec1 [true]
hours1:  { filter: "isInBusinessHours" }         ← dec1 [false]
wa1:     { whatsappTemplateId: WA_REAT_2 }       ← hours1 [true]          (benefício com prazo de 7 dias)
wait2:   { secondsToWait: 604800 }               ← wa1                    (D14)
dec2:    { filter: "isCustomerPlacedOrder" }     ← wait2
email3:  { emailTemplateId: EMAIL_REAT_3 }       ← dec2 [false]           (última chamada do prazo)
```

Hibernando: só `email1` (oferta única) → `wait1` (7 dias) → `dec1` → `tag1`/`email3` "última chance"; nada depois. Quem não responde vai para a audiência de sunset e deixa de receber promoção.

## 6. Promoção de calendário com lembrete e última chamada

Campanha: `trigger: "audience"`, `audienceId: AUD_PROMO` (segmento alvo com `notPurchasedDaysAgo 7`), `scheduling: "once"`, `scheduledTime` = D-7 às 09:00 de Brasília em UTC (`T12:00:00.000Z`), `includeExistingMembers`. Um disparo e duas ondas condicionadas: lembrete em D-1 para quem não comprou, última chamada em D0 por SMS/WhatsApp para quem ainda não comprou. Campeões não recebem cupom: ou ficam fora da audiência, ou passam por `audience` de exclusão.

```
email1:  { emailTemplateId: EMAIL_PROMO_D7 }     setAsInitialNode: true   (abertura da oferta)
wait1:   { secondsToWait: 518400 }               ← email1                 (6 dias → D-1)
dec1:    { filter: "isCustomerPlacedOrder" }     ← wait1
tag1:    { chatTagId: TAG_COMPROU_PROMO }        ← dec1 [true]
email2:  { emailTemplateId: EMAIL_PROMO_D1 }     ← dec1 [false]           (lembrete: termina amanhã)
wait2:   { secondsToWait: 86400 }                ← email2                 (D0)
dec2:    { filter: "isCustomerPlacedOrder" }     ← wait2
hours2:  { filter: "isInBusinessHours" }         ← dec2 [false]
sms2:    { smsTemplateId: SMS_PROMO_D0 }         ← hours2 [true]          (última chamada; ou WA_PROMO_D0)
```

Datas: use `shared/calendario-varejo-br.md` para D0 e o T-menos; `scheduledTime` em UTC com `Z`. Para reaproveitar na próxima data: `duplicate_message_campaign` com nova audiência e `scheduledTime`, depois troque os templates com `update_message_campaign_flow_node`. A/B de assunto (duas peças para `email1`): `ab1: { abTestVariantsCount: 2 }` como inicial e `email1a`/`email1b` como filhos **[verificar edges de variante]**.

## 7. Blocos reutilizáveis

- **Horário comercial**: `hours: { filter: "isInBusinessHours" }` → `[true]` envia; `[false]` → `wait 43200` → envia (segundo nó com o mesmo template). Use antes de todo WhatsApp e SMS.
- **Saída por compra**: `wait N` → `{ filter: "isCustomerPlacedOrder" }` → `[true]` tag (opcional) e fim; `[false]` próximo toque.
- **Só quem tem email**: `{ filter: "hasCustomerEmail" }` → `[true]` email; `[false]` WhatsApp/SMS. Útil quando a audiência veio da CDP ou de WhatsApp.
- **Não vender durante atendimento**: `{ filter: "hasOpenTicket" }` → `[true]` fim (ou `wait 259200` e reavaliar); `[false]` segue.
- **Supressão por audiência**: `{ filter: "audience", metadata: <AudienceFilters ou CDP> }` → `[true]` fim; `[false]` segue **[verificar shape de envio]**.
- **Registro de resultado**: `{ chatTagId }` no ramo `true` de `isCustomerPlacedOrder` e no fim do fluxo sem compra, para o `adstart-campaign-review` e para supressões futuras.
