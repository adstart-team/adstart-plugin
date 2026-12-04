# Onsite: popups e barras

Quando ler: o usuário pede popup, pop-up, modal, barra, captura de email ou WhatsApp no site, cupom de primeira compra no site, exit intent, aviso de frete, roleta de cupom, ou quer publicar, pausar ou corrigir um popup que já existe.

O popup é a única peça que o cliente vê antes de ser cliente, e a mais fácil de fazer mal: cobre o produto, aparece no checkout, pede email sem dizer por quê, mostra cupom diferente do email. Aqui sai só o ativo onsite; a campanha multicanal está em `references/jornadas.md`.

## Regras de operação

- Criar, atualizar e pausar são actions: só com pedido explícito do usuário e confirmação. Tudo nasce como rascunho (`status: "draft"`).
- **Publicar não é com a skill**: `publish_onsite_popup` não se chama, nem com pedido ("publica", "coloca no ar", "ativa"). O pedido vira o pré-voo e a frase "publique na interface da Adstart". Pausar (`pause_onsite_popup`) só com pedido próprio ("pausa", "tira do ar").
- Não envie `businessId` em nenhuma action de popup: o contexto do `execute` injeta e enviar dá erro. (Em `create_knowledge_base` é o contrário; não generalize entre domínios.)
- Nunca crie campanha nem nó aqui. Entregue o id do popup para a automação ou para o usuário.

## Fluxo

1. **Brief e contexto.** O brief da campanha (ver `references/calendario-e-ofertas.md`) dá objetivo, oferta, prazo, segmento e CTA. Sem brief, extraia do pedido e pergunte só o que bloqueia: **código do cupom** (nunca invente), URL de destino, prazo. Cores, logo e fonte vêm da seção 4 do `contexto-da-loja` (senão, do site, e diga que é premissa); oferta, desconto máximo e frete, da seção 5.
2. **Inventário.** `list_onsite_popups` projetado (código abaixo). Dois motivos: evitar duplicata quando o pedido é "corrige", "ativa" ou "muda o cupom" de algo que existe (aí é `update_onsite_popup`, não `create`), e saber o que já está **publicado** nas mesmas páginas, porque o visitante só deve ver um popup por página.
3. **Catálogo.** Na primeira vez na conversa, `get_onsite_popup_creation_catalog` sem `elementType` (resumo + recipes) e depois com `elementType` e `detailLevel: "full"` só para os elementos que vai usar. Se o catálogo mostrar campo, estilo ou valor que esta referência não tem, o catálogo manda.
4. **Tipo**, pela tabela abaixo, decidido pelo objetivo e não pelo nome que o usuário deu.
5. **Montar** os campos, rodar o pré-voo, mostrar o resumo ao usuário e criar só com o "sim".
6. **Criar e conferir o eco** com `get_onsite_popup`. Relatar.

## Escolher o tipo

| Objetivo | Recipe do catálogo | Gatilho e frequência | Elementos | Modelo |
|---|---|---|---|---|
| Captar cliente (email/WhatsApp) com cupom de 1ª compra | `lead_capture` + `coupon_offer` | `delay` 5 a 8 s, 1 vez por 72 a 168 h | text, email, (phone), checkbox, link, button; step `success` com `couponText` | A |
| Avisar oferta ou data (barra) | `coupon_offer` sem captura | `immediately`, 1 por 24 h | text, couponText ou link, button | B |
| Segurar quem vai sair do carrinho | `exit_intent` | `exit`, 1 por 12 h | text, (couponText), button, link | C |
| Avisar frete (grátis acima de X, prazo) | aviso sem captura | `immediately` ou `delay` 3 s, 1 por 24 h | text, link | D |
| Captar com um campo do nicho (porte do pet, tamanho, tipo de pele, esporte) | `lead_capture` + 1 elemento de escolha | `delay` 5 a 8 s | text, email, 1 campo ★ do nicho (ver `references/catalogo-e-cdp.md`), checkbox, button | A + campo; sem elemento de escolha no catálogo, o `success` leva ao formulário de 1 pergunta |
| Gamificar captura (roleta) | `spin_to_win` | `delay` 3 s, 1 por 24 h | text, spinToWin, email | só com cupons reais fornecidos pelo usuário |
| Botão flutuante de WhatsApp | `kind: "whatsappButton"` | sem gatilho | text, name, phone, button | se já existir na conta, reaproveite |

Recipes do catálogo e seus padrões: `lead_capture` (delay 5 s, 1/24 h), `coupon_offer` (exit, 1/24 h), `exit_intent` (exit, 1/12 h), `newsletter_signup` (delay 8 s, 1/48 h), `spin_to_win` (delay 3 s, 1/24 h). Cada recipe traz `exampleConfig` completo com `detailLevel: "full"`.

Popup de captura mostra o cupom **só depois** do envio, no step `success`. Código no step do formulário entrega o desconto sem o cadastro.

## Campos do popup

`create_onsite_popup` devolve `{ popup: { id, status: "draft", ... } }`. `update_onsite_popup` tem os mesmos campos, todos opcionais, mais `id`. `pause_onsite_popup` recebe só `{ id }` (`publish_onsite_popup` também, mas a skill não o usa).

| Campo | Obrig. | Valores e regra |
|---|---|---|
| `name` | sim | `Loja \| Objetivo \| Campanha ou data` (ex.: `{Loja} \| Captura cupom 10% \| Black Friday 2026`) |
| `kind` | não | `popup` (padrão) ou `whatsappButton` |
| `deviceTarget` | sim | `both` por padrão; `desktop`/`mobile` quando o layout não cabe nos dois (480 px com 6 campos não cabe no celular: faça dois popups ou corte campos) |
| `positionDesktop` | sim | `center`, `topLeft`, `topRight`, `bottomLeft`, `bottomRight`. Captura e exit no centro; avisos em canto, sem cobrir o produto |
| `positionMobile` | sim | `center`, `top`, `bottom`. Avisos em `top`: `bottom` cobre o botão "Comprar" fixo de muitas lojas |
| `triggerConfig` | não | `{ type, value?, frequencyCap: { maxViews, windowHours } }`. Sempre com `frequencyCap` |
| `locationMode` | sim | `all` só para captura genérica; `specific` + `pages` para carrinho, coleção; `pattern` + `urlPatterns` para famílias de URL. Nunca checkout ou pagamento |
| `scheduleStartAt`, `scheduleEndAt` | não | ISO UTC com `Z`, iguais ao prazo do brief. 00:00 de Brasília do dia `dd` = `ddT03:00:00.000Z` |
| `draftConfig` | não | `{ steps: [form, success?], style }` |

```json
{ "type": "immediately" }
{ "type": "delay", "value": 5, "frequencyCap": { "maxViews": 1, "windowHours": 24 } }
{ "type": "exit", "frequencyCap": { "maxViews": 1, "windowHours": 12 } }
```

`value` de `delay` é em segundos. `scroll` e `inactivity` aparecem na descrição do campo, mas sem formato de `value` documentado; o formato dos itens de `pages`/`urlPatterns` também não (path? URL completa? glob?). Comece com paths (`/carrinho`), confira o eco em `get_onsite_popup` e diga ao usuário o que o backend aceitou.

## `draftConfig`: steps e elementos

Raiz `{ steps: PopupStep[], style? }`; step `{ id, type: "form" | "success", elements, style? }`; elemento `{ id, type, content?, label?, placeholder?, required?, variant?, style?, segments?, columns? }`. Pelo menos um step; todo step e todo elemento com `id` único.

| Tipo | Obrigatório | Notas |
|---|---|---|
| `text` | `content` (texto ou HTML simples) | `variant`: `body`, `title`, `subtitle`, `caption` |
| `image` | `content` (URL https) | `label` é o alt |
| `email`, `name`, `phone` | — | `label`, `placeholder`, `required`. `name` só se o fluxo usa; `phone` quando o seguinte usa WhatsApp |
| `button` | `content` | um CTA principal por step; `style.buttonFullWidth: "true"`. Não tem `linkUrl` |
| `checkbox` | `label` | consentimento; `required: false` no de marketing |
| `custom` | `label` | pergunta livre em texto |
| `couponText` | `content` (código) | `style.copyButtonLabel`, `borderStyle`, `borderColor`. Nunca invente cupom |
| `link` | `content`, `style.linkUrl` | `style.linkOpenNewTab: "true"`; URL http/https ou path interno |
| `html` | `content` | sem script, iframe ou estilo perigoso |
| `columns` | `columns: [{ id, elements }]` | `style.columnsCount` 2 a 4, `fixedWidths` ("50,50"), `columnsGap`, `contentAlignment`; sem `columns` aninhado |
| `spinToWin` | `segments: [{ id, label, weight, prize: { type: "coupon", coupon } \| { type: "none" } }]` | `style.spinButtonText`; prêmios só com cupons do usuário |

Estilos de elemento (strings CSS): `color`, `backgroundColor`, `fontSize`, `fontWeight`, `textAlign`, `padding`, `borderRadius`.

`style` da raiz não está no catálogo; observado em popups reais: `width` (420 a 480 px é o padrão seguro), `height`, `padding`, `borderRadius`, `backgroundColor`, `overlayColor` (`#00000066`), `contentAlignX`, `contentAlignY`, `layoutVariant` (`noBackground`, `backgroundImage` + `heroImageUrl`), `boxShadow`, `closeButtonSize`, `closeButtonColor`, `closeButtonOffsetX`, `closeButtonOffsetY`, `closeButtonStrokeWidth`. Para `whatsappButton`: `whatsappPhone`, `whatsappMessage`, `whatsappButtonLabel`, `whatsappButtonColor`, `whatsappButtonPosition`, `whatsappShowInitialBubble`, `popupWidth`.

## Regras de UX

| Regra | Por quê |
|---|---|
| **Um popup por página.** No inventário, veja o que está `published` com `all` ou nas mesmas `pages`. Precisa de dois? Separe por página ou dispositivo | dois no mesmo pageview competem, e o segundo fecha a aba |
| **Nunca no checkout**, pagamento ou confirmação. No carrinho, só `exit` | interromper o checkout derruba a conversão da loja inteira |
| **Mobile não cobre o CTA de compra.** Avisos em `top`; captura em `center` com no máximo 3 campos, botão largo, título em até 2 linhas; nunca `bottom` em página de produto | o "Comprar" fixo no rodapé é o botão que paga a conta |
| **Frequência sempre definida.** Captura 1 por 72 a 168 h (mínimo 24; 168 com tráfego recorrente). Exit 1 por 12 a 24 h. Aviso 1 por 24 h | quem fechou já disse não |
| **Gatilho dá tempo de ver a loja.** Captura com `delay` 5 a 8 s, nunca `immediately` na home. `immediately` só para aviso curto sem formulário | pedir email antes de mostrar um produto é pedir sem oferecer |
| **Consentimento no formulário.** `checkbox` dizendo o uso + `link` da política de privacidade; um checkbox por canal quando houver telefone | LGPD; sem isso o cadastro não entra em campanha e a audiência de boas-vindas nasce suja |
| **Cupom do popup = cupom do brief**: código, valor, validade, mínimo e exclusões iguais ao email e ao WhatsApp. Só no `success` | divergência entre canais é a reclamação nº 1 do atendimento |
| **Agenda igual ao prazo** (`scheduleEndAt` no fim da validade) | popup sem agenda sobrevive à oferta; o cliente copia cupom morto e abre conversa |
| **Um CTA por step**, em verbo, na cor primária. Secundário como `link` | dois botões dividem o clique |
| **Fechar fácil.** Overlay translúcido, botão de fechar visível, nada `required` que o cliente não precise dar | popup difícil de fechar é penalizado pelo Google no mobile |
| **Nada inventado.** Frete, prazo, troca, "mais vendido" só com dado do contexto, do site ou da análise | |
| **Suprimir quem já comprou**: hoje não há filtro por audiência no popup; compense com agenda curta e janela longa no `frequencyCap` | cupom de 1ª compra para cliente fiel desvaloriza a marca |

## Modelos

**A. Captura com cupom.** `deviceTarget: "both"`, centro/centro, `{ type: "delay", value: 6, frequencyCap: { maxViews: 1, windowHours: 168 } }`, `locationMode: "all"` (ou `pattern` só em coleções), agenda = validade do cupom.

```json
{ "style": { "width": "440px", "padding": "28px", "borderRadius": "12px", "backgroundColor": "#ffffff", "overlayColor": "#00000066", "contentAlignX": "left", "contentAlignY": "center" },
  "steps": [
    { "id": "form", "type": "form", "elements": [
      { "id": "brand", "type": "text", "variant": "caption", "content": "<p><strong>LOJA</strong></p>", "style": { "color": "#6b7280", "fontSize": "12px" } },
      { "id": "headline", "type": "text", "variant": "title", "content": "<p>10% na sua primeira compra</p>", "style": { "fontSize": "26px", "fontWeight": "700" } },
      { "id": "intro", "type": "text", "content": "<p>Deixe seu email e receba o cupom agora. Vale até 30/11 em todo o site.</p>" },
      { "id": "email", "type": "email", "label": "Email", "placeholder": "seu@email.com", "required": true },
      { "id": "consent", "type": "checkbox", "label": "Quero receber ofertas e novidades por email. Posso cancelar quando quiser.", "required": false },
      { "id": "privacy", "type": "link", "content": "Política de privacidade", "style": { "linkUrl": "https://www.loja.com.br/politica-de-privacidade", "linkOpenNewTab": "true", "fontSize": "12px" } },
      { "id": "cta", "type": "button", "content": "Quero meu cupom", "style": { "buttonFullWidth": "true", "backgroundColor": "#COR_PRIMARIA", "color": "#ffffff", "borderRadius": "8px", "padding": "14px" } } ] },
    { "id": "success", "type": "success", "elements": [
      { "id": "success-title", "type": "text", "variant": "title", "content": "<p>Seu cupom chegou</p>" },
      { "id": "coupon", "type": "couponText", "content": "BEMVINDO10", "style": { "borderStyle": "dashed", "borderColor": "#e5e7eb", "copyButtonLabel": "Copiar" } },
      { "id": "success-body", "type": "text", "content": "<p>Use no carrinho até 30/11. Não cumulativo com outras promoções.</p>" } ] } ] }
```

Com WhatsApp: acrescente `{ "id": "phone", "type": "phone", "label": "WhatsApp (opcional)", "required": false }` e um segundo checkbox (`whatsapp_consent`) com texto próprio. Se passar de 3 campos no celular, deixe só o email.

**B. Aviso de oferta (barra).** Sem captura. `positionDesktop: "topRight"` (ou `bottomRight`), `positionMobile: "top"`, `immediately` 1/24 h, `all` ou `pattern` nas coleções da oferta, agenda = prazo, `width` 360 px, `overlayColor: "#00000000"`. Elementos: título ("Black Friday: até 40% off até domingo"), `couponText` se a oferta é por cupom, destino (`button` não tem `linkUrl`: use `link` estilizado como botão, ou `button` + `link` "Ver ofertas"; confira o eco), caption com regras ("em produtos selecionados").

**C. Exit intent no carrinho.** `locationMode: "specific"`, `pages: ["/carrinho"]`, `exit` 1/12 h, `deviceTarget: "desktop"` (exit por mouse não existe em toque; no celular, `inactivity` só depois de confirmar o formato), centro. Elementos: título ("Seu carrinho ainda está aqui"), a objeção que a loja resolve (frete, troca, parcelamento: só o que ela promete), `couponText` **apenas** se o brief tiver cupom de recuperação (desconto automático no exit ensina a abandonar; prefira frete ou prazo), `button` "Finalizar compra", `link` "Falar no WhatsApp" quando a loja atende. Sem formulário.

**D. Aviso de frete.** `positionDesktop: "bottomRight"`, `positionMobile: "top"`, `delay` 3 s, 1/24 h, `pattern` em produto/coleção ou `all`. Elementos: texto ("Frete grátis acima de R$ 199 para todo o Brasil") e `link` "Ver prazos" para a página de entrega. Valor e condição do contexto (seção 5) ou do site, nunca de memória.

**Roleta.** `segments` com os cupons que o usuário deu, `weight` por fatia e fatias `{ type: "none" }` se ele quiser. Peça os códigos e o peso; o maior prêmio não passa do desconto máximo da seção 5 do contexto.

## Copy

- Título: a promessa com número, até 7 palavras ("10% off", "Frete grátis acima de R$ 199").
- Linha de apoio: o motivo e o prazo ("só até domingo", "para a primeira compra") e o que a pessoa recebe se deixar o email.
- CTA: verbo + ganho ("Quero meu cupom", "Finalizar compra", "Ver ofertas"). Nunca "Enviar", "OK", "Cadastrar".
- Recusa, se houver texto: sem culpa ("Agora não"), nunca "Não quero desconto".
- Consentimento em uma frase: canal, conteúdo e que dá para cancelar.
- Voz da loja (seção 4 do contexto): tratamento, emoji, exclamação; nome da loja em caption no topo. Sem "lead", "oportunidade", "ticket", "conversão" nem as demais palavras proibidas de `references/voz-e-copy.md`.
- Mesma promessa, cupom, prazo, destino e tratamento do email e do WhatsApp da campanha (tabela de consistência em `references/voz-e-copy.md`).

## Pré-voo (não há validador; confira à mão)

Antes de mostrar o resumo para o "sim": cupom e regras iguais ao brief e às outras peças; consentimento + política em todo formulário com email ou telefone; nenhum checkout em `pages`/`urlPatterns` e nenhum outro `all` publicado; mobile com até 3 campos, `buttonFullWidth`, título em 2 linhas, nada em `bottom`; `frequencyCap` (exit ≥ 12 h, captura ≥ 24 h); agenda = prazo, UTC com `Z`; um CTA por step; voz da loja sem palavra proibida.

## Código

```js
// catálogo: resumo + detalhe só dos elementos que vai usar
const c = await tools.call_tool({ capabilityId: "get_onsite_popup_creation_catalog", input: {} });
const detail = {};
for (const t of ["text", "email", "checkbox", "button", "couponText", "link"]) {
  const r = await tools.call_tool({ capabilityId: "get_onsite_popup_creation_catalog", input: { elementType: t, detailLevel: "full" } });
  const e = (r.elements || [])[0] || {};
  detail[t] = { required: e.requiredFields, optional: e.optionalFields, styles: (e.styles || []).map(s => s.name), example: e.examples && e.examples[0], notes: e.notes };
}
return { contract: c.documentContract, lifecycle: c.lifecycle, elements: (c.elements || []).map(e => e.type + ": " + e.description), recipes: (c.recipes || []).map(r => ({ id: r.id, trigger: r.recommendedTrigger, elements: r.recommendedElements, notes: r.notes })), detail };
```

```js
// inventário projetado: draftConfig/publishedConfig inteiros estouram (8 popups passam de 30 KB)
const l = await tools.call_tool({ capabilityId: "list_onsite_popups", input: { page: 1, recordsPerPage: 50 } });
return { total: l.total, popups: (l.popups || []).map(p => ({ id: p.id, name: p.name, kind: p.kind, status: p.status, device: p.deviceTarget, pos: p.positionDesktop + "/" + p.positionMobile, trigger: p.triggerConfig, location: p.locationMode, pages: p.pages, urlPatterns: p.urlPatterns, start: p.scheduleStartAt, end: p.scheduleEndAt, publishedVersion: p.publishedVersion, elements: ((p.draftConfig || {}).steps || []).map(s => s.id + ":" + (s.elements || []).map(e => e.type).join(",")) })) };
```

```js
// criar (com pedido explícito) e conferir o eco
const input = { name: "...", deviceTarget: "both", positionDesktop: "center", positionMobile: "center", triggerConfig: { type: "delay", value: 6, frequencyCap: { maxViews: 1, windowHours: 168 } }, locationMode: "all", scheduleStartAt: "2026-11-20T03:00:00.000Z", scheduleEndAt: "2026-12-01T02:59:59.999Z", draftConfig: { /* modelo */ } };
const created = await tools.call_tool({ capabilityId: "create_onsite_popup", input });
const p = (await tools.call_tool({ capabilityId: "get_onsite_popup", input: { id: created.popup.id } })).popup;
const same = JSON.stringify(input.draftConfig) === JSON.stringify(p.draftConfig);
return { id: p.id, status: p.status, trigger: p.triggerConfig, location: p.locationMode, pages: p.pages, urlPatterns: p.urlPatterns, start: p.scheduleStartAt, end: p.scheduleEndAt, draftEqualsSent: same, draftConfig: same ? undefined : p.draftConfig };
```

```js
// atualizar ou pausar (cada um com pedido explícito), sempre seguido de get; publicar é do usuário, na interface
const id = "...";
await tools.call_tool({ capabilityId: "update_onsite_popup", input: { id, triggerConfig: { type: "exit", frequencyCap: { maxViews: 1, windowHours: 12 } } } });
// await tools.call_tool({ capabilityId: "pause_onsite_popup", input: { id } });
const p = (await tools.call_tool({ capabilityId: "get_onsite_popup", input: { id } })).popup;
return { id, status: p.status, publishedVersion: p.publishedVersion, publishedAt: p.publishedAt, updatedAt: p.updatedAt, publishedEqualsDraft: JSON.stringify(p.publishedConfig) === JSON.stringify(p.draftConfig) };
```

Quando o usuário disser que publicou na interface, confira com o `get`: `status: "published"`, `publishedVersion` incrementada e `publishedAt`. Depois de pausar, `status: "paused"`.

## Armadilhas verificadas

- O backend sanitiza HTML e remove `linkUrl` e `image.content` fora de http/https: `link` ou `image` podem voltar diferentes. Compare sempre o eco e reporte a diferença.
- `update_onsite_popup` em popup publicado muda só o `draftConfig`; `publishedConfig` e `publishedVersion` ficam iguais, e o site mostra a versão antiga até o usuário publicar de novo na interface. Avise.
- Não existe `delete_onsite_popup`: rascunho errado fica na conta. Corrija com `update` no mesmo `id`; nunca crie um segundo igual.
- Datas sem `Z` são rejeitadas (o erro diz o campo).
- `list_onsite_popups` é paginado (`page` a partir de 1, `recordsPerPage`) e traz as configs inteiras: projete.
- Sem métrica por popup. Para medir, `navigation_event_metrics` com `groupBy: "event_type"` e `eventTypes: ["popup_viewed", "popup_clicked", "popup_submitted"]` devolve `requestId`; o CSV segue os modos de `references/mcp.md` e não tem quebra por popup confirmada.

## Relato ao usuário

Id, nome, status, tipo, gatilho e frequência, páginas, agenda, um elemento por linha, o cupom usado, diferenças do eco e o que ficou pendente (publicação, logo, URL, formato de `pages` aceito). O id vai para a linha "onsite" do brief da campanha.
