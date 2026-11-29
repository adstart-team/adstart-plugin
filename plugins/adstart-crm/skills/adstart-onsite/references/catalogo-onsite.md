# Catálogo onsite verificado e código das chamadas

Verificado em 16 out 2026 numa conta de teste com `get_schema` full, `get_onsite_popup_creation_catalog` (resumo e full por elemento) e os popups existentes nela. Tudo via `execute` do MCP da Adstart: `await tools.call_tool({ capabilityId, input })` e `return` projetado.

## Sumário

1. Campos do popup (create/update)
2. `triggerConfig`, posições, dispositivo, localização, agenda
3. `draftConfig`: steps, elementos e estilos
4. `style` da raiz (observado em popups reais)
5. Código: catálogo, listar, criar, consultar, atualizar, publicar, pausar
6. Erros e comportamentos conhecidos

## 1. Campos do popup

`create_onsite_popup` (action; devolve `{ popup: { id, status: "draft", ... } }`):

| Campo | Obrigatório | Valores |
|---|---|---|
| `name` | sim | texto |
| `kind` | não | `popup` (padrão) ou `whatsappButton` |
| `templateId` | não | id de template; não usado por esta skill |
| `deviceTarget` | sim | `both`, `desktop`, `mobile` |
| `positionDesktop` | sim | `center`, `topLeft`, `topRight`, `bottomLeft`, `bottomRight` |
| `positionMobile` | sim | `center`, `top`, `bottom` |
| `triggerConfig` | não | objeto (seção 2) |
| `locationMode` | sim | `all`, `specific`, `pattern` |
| `pages` | não | array; usado com `specific` |
| `urlPatterns` | não | array; usado com `pattern` |
| `scheduleStartAt`, `scheduleEndAt` | não | string ISO 8601 UTC com `Z` |
| `draftConfig` | não | `OnsitePopupConfig` (seção 3) |

`update_onsite_popup` tem os mesmos campos, todos opcionais, mais `id` obrigatório. `publish_onsite_popup` e `pause_onsite_popup` recebem só `id`. Não envie `businessId` em nenhuma delas: o contexto do `execute` injeta.

Um popup lido por `get_onsite_popup`/`list_onsite_popups` tem: `id`, `businessId`, `kind`, `name`, `status` (`draft`, `published`, `paused`), `templateId`, `deviceTarget`, `positionDesktop`, `positionMobile`, `triggerConfig`, `locationMode`, `pages`, `urlPatterns`, `scheduleStartAt`, `scheduleEndAt`, `draftConfig`, `publishedConfig`, `publishedVersion` (0 = nunca publicado), `publishedAt`, `createdAt`, `updatedAt`.

## 2. Gatilho, posição, dispositivo, localização, agenda

`triggerConfig` conforme os recipes do catálogo e popups reais:

```json
{ "type": "immediately" }
{ "type": "delay", "value": 5, "frequencyCap": { "maxViews": 1, "windowHours": 24 } }
{ "type": "exit", "frequencyCap": { "maxViews": 1, "windowHours": 12 } }
```

`value` de `delay` é em segundos (recipes usam 3, 5 e 8). `frequencyCap.maxViews` é quantas vezes o visitante vê o popup dentro de `windowHours`; os recipes usam 1 vez por 12, 24 ou 48 h, e os popups de captura da conta usam 168 h. `scroll` e `inactivity` constam na descrição do campo, sem exemplo de `value` (percentual? segundos?): se usar, confira em `get_onsite_popup` e registre.

Recipes do catálogo (`id` → gatilho recomendado → elementos): `lead_capture` (delay 5 s, 1/24 h; text, email, checkbox, button), `coupon_offer` (exit, 1/24 h; text, couponText, email, button), `exit_intent` (exit, 1/12 h; text, button, link), `newsletter_signup` (delay 8 s, 1/48 h; text, email, checkbox, button), `spin_to_win` (delay 3 s, 1/24 h; text, spinToWin, email). Cada recipe traz `exampleConfig` completo: peça-o com `detailLevel: "full"` quando quiser o exemplo oficial.

`locationMode`: `all` em todas as páginas; `specific` com `pages`; `pattern` com `urlPatterns`. Nenhum popup da conta usa `specific`/`pattern`, e o catálogo não descreve o formato dos itens (path, URL completa, glob?). Comece com paths (`/carrinho`) e confira o eco em `get_onsite_popup`.

Agenda: `scheduleStartAt`/`scheduleEndAt` em UTC com `Z`. Popup real da conta: `"2026-02-25T09:30:00.000Z"` a `"2026-03-01T23:00:00.000Z"`. Dia local de Brasília `dd` começa em `ddT03:00:00.000Z`.

## 3. `draftConfig`

Contrato (`documentContract`): raiz `{ steps: PopupStep[], style?: Record<string,string> }`; step `{ id, type: "form" | "success", elements: PopupElement[], style? }`; elemento `{ id, type, content?, label?, placeholder?, required?, variant?, style?, segments?, columns? }`. `steps` precisa de pelo menos um item; todo step e todo elemento precisam de `id` único. O backend **sanitiza HTML e links** antes de persistir.

| Tipo | Obrigatórios | Opcionais | Notas do catálogo |
|---|---|---|---|
| `text` | `id`, `type`, `content` (texto ou HTML seguro) | `variant` (`body`, `title`, `subtitle`, `caption`), `style` | chamadas e parágrafos; CTA é `button` |
| `image` | `content` (URL https) | `label` (alt), `style` | só URLs http/https |
| `email` | — | `label`, `placeholder`, `required`, `style` | captura de lead |
| `name` | — | `label`, `placeholder`, `required`, `style` | só quando o lead precisa de nome |
| `phone` | — | `label`, `placeholder`, `required`, `style` | quando o fluxo seguinte usa telefone/WhatsApp |
| `button` | `content` (texto) | `style` (+ `buttonFullWidth: "true"`) | um CTA principal por step |
| `checkbox` | `label` (texto de aceite) | `required`, `style` | consentimento/opt-in |
| `custom` | `label` | `placeholder`, `required`, `style` | pergunta livre (texto) |
| `couponText` | `content` (código) | `style` (+ `copyButtonLabel`, `borderStyle`, `borderColor`) | bloco copiável; nunca invente cupom |
| `link` | `content`, `style.linkUrl` | `style.linkOpenNewTab: "true"`, `label` | URL http/https ou path interno; inseguras são removidas |
| `html` | `content` | `style` | sem script, iframe ou estilo perigoso |
| `columns` | `columns: [{ id, elements }]` | `style.columnsCount` (2, 3, 4), `fixedWidths` ("50,50"), `columnsGap`, `contentAlignment` (`top`, `middle`, `bottom`) | sem `columns` aninhado |
| `spinToWin` | `segments: [{ id, label, weight, prize: { type: "coupon", coupon } \| { type: "none" } }]` | `style.spinButtonText` | prêmios só com cupons do usuário |

Estilos comuns a todos (`style.*`, valores string CSS): `color`, `backgroundColor`, `fontSize` (`16px`), `fontWeight` (`400`, `600`, `700`), `textAlign` (`left`, `center`, `right`), `padding` (`12px 16px`), `borderRadius` (`8px`).

Exemplos oficiais: `{ "id": "headline", "type": "text", "variant": "title", "content": "<p>Ganhe 10% na sua primeira compra</p>", "style": { "textAlign": "center", "fontSize": "24px", "fontWeight": "700" } }`, `{ "id": "cta", "type": "button", "content": "Quero meu cupom", "style": { "buttonFullWidth": "true", "backgroundColor": "#111827", "color": "#ffffff", "borderRadius": "8px" } }`, `{ "id": "coupon", "type": "couponText", "content": "WELCOME10", "style": { "backgroundColor": "#ffffff", "borderStyle": "dashed", "borderColor": "#e2e8f0" } }`, `{ "id": "consent", "type": "checkbox", "label": "Aceito receber comunicacoes promocionais.", "required": false }`.

## 4. `style` da raiz (observado, não documentado no catálogo)

Popups reais da conta usam: `width` (`420px`, `480px`), `height` (`420px`…), `padding` (`28px`), `borderRadius` (`8px`, `22px`), `backgroundColor`, `overlayColor` (`#00000066`), `contentAlignX` (`left`, `center`), `contentAlignY` (`top`, `center`), `layoutVariant` (`noBackground`, `backgroundImage`), `heroImageUrl` (com `backgroundImage`), `boxShadow`, `closeButtonSize`, `closeButtonColor`, `closeButtonOffsetX`, `closeButtonOffsetY`, `closeButtonStrokeWidth`. Para `kind: "whatsappButton"`: `whatsappPhone`, `whatsappMessage`, `whatsappButtonLabel`, `whatsappButtonColor`, `whatsappButtonPosition`, `whatsappShowInitialBubble`, `popupWidth`. Use só o que precisa; `width` 420 a 480 px e `overlayColor` com transparência são o padrão seguro.

## 5. Código

```js
// catálogo: resumo (uma vez por sessão) e detalhe só dos elementos que vai usar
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
// inventário projetado (evitar duplicata e conflito de página)
const l = await tools.call_tool({ capabilityId: "list_onsite_popups", input: { page: 1, recordsPerPage: 50 } });
return { total: l.total, popups: (l.popups || []).map(p => ({ id: p.id, name: p.name, kind: p.kind, status: p.status, device: p.deviceTarget, pos: p.positionDesktop + "/" + p.positionMobile, trigger: p.triggerConfig, location: p.locationMode, pages: p.pages, urlPatterns: p.urlPatterns, start: p.scheduleStartAt, end: p.scheduleEndAt, publishedVersion: p.publishedVersion, publishedAt: p.publishedAt, elements: ((p.draftConfig || {}).steps || []).map(s => s.id + ":" + (s.elements || []).map(e => e.type).join(",")) })) };
```

```js
// criar (só com pedido explícito) e validar o eco
const input = { name: "...", deviceTarget: "both", positionDesktop: "center", positionMobile: "center", triggerConfig: { type: "delay", value: 5, frequencyCap: { maxViews: 1, windowHours: 72 } }, locationMode: "all", scheduleStartAt: "2026-11-20T03:00:00.000Z", scheduleEndAt: "2026-11-30T02:59:59.999Z", draftConfig: { /* ver ux-e-modelos.md */ } };
const created = await tools.call_tool({ capabilityId: "create_onsite_popup", input });
const id = created.popup.id;
const g = await tools.call_tool({ capabilityId: "get_onsite_popup", input: { id } });
const p = g.popup;
const sent = JSON.stringify(input.draftConfig), got = JSON.stringify(p.draftConfig);
return { id, status: p.status, trigger: p.triggerConfig, location: p.locationMode, pages: p.pages, urlPatterns: p.urlPatterns, start: p.scheduleStartAt, end: p.scheduleEndAt, draftEqualsSent: sent === got, draftConfig: sent === got ? undefined : p.draftConfig };
```

```js
// atualizar, publicar ou pausar (cada um só com pedido explícito), sempre seguido de get
const id = "...";
await tools.call_tool({ capabilityId: "update_onsite_popup", input: { id, triggerConfig: { type: "exit", frequencyCap: { maxViews: 1, windowHours: 12 } } } });
// await tools.call_tool({ capabilityId: "publish_onsite_popup", input: { id } });
// await tools.call_tool({ capabilityId: "pause_onsite_popup", input: { id } });
const g = await tools.call_tool({ capabilityId: "get_onsite_popup", input: { id } });
const p = g.popup;
return { id, status: p.status, publishedVersion: p.publishedVersion, publishedAt: p.publishedAt, trigger: p.triggerConfig, updatedAt: p.updatedAt, publishedEqualsDraft: JSON.stringify(p.publishedConfig) === JSON.stringify(p.draftConfig) };
```

```js
// medir (leitura): eventos de popup na navegação; sem quebra por popup confirmada
const end = new Date().toISOString(), start = new Date(Date.now() - 30 * 86400000).toISOString();
const r = await tools.call_tool({ capabilityId: "navigation_event_metrics", input: { startDate: start, endDate: end, groupBy: "event_type", eventTypes: ["popup_viewed", "popup_clicked", "popup_submitted"] } });
return { requestId: r.requestId, status: r.status }; // depois check_resource e baixe o CSV (shared/mcp-fontes.md)
```

## 6. Erros e comportamentos conhecidos

- `businessId` no input de `create_onsite_popup`: o schema diz para não enviar (é injetado). Em `create_knowledge_base`, ao contrário, é obrigatório; não generalize entre domínios.
- Datas sem `Z` são rejeitadas; o erro lista o campo.
- O backend sanitiza `content` HTML e remove `linkUrl`/`image.content` fora de http/https: compare o eco. `label` de `image` é o alt.
- Popup publicado + `update_onsite_popup` = `draftConfig` novo, `publishedConfig` antigo e `publishedVersion` igual: o site continua mostrando a versão antiga até `publish_onsite_popup`.
- `list_onsite_popups` é paginado (`page` a partir de 1, `recordsPerPage`) e traz `draftConfig`/`publishedConfig` inteiros; projete.
- Não existe `delete_onsite_popup`; rascunhos errados ficam na conta. Prefira `update` a criar outro.
