# Fluxo no MCP para templates de push

Todas as chamadas passam por `execute` do MCP da Adstart (Code Mode) com o `businessId` da loja escolhida: `await tools.call_tool({ capabilityId, input })` e `return` só do que vai ler. Conferido com `get_schema` (detail `full`) e `list_push_templates` em 16 out 2026 numa conta de teste.

## Sumário

1. Contrato de `create_push_template`
2. `bodyVariables`
3. Ícone, badge e imagem
4. Templates existentes
5. Criar
6. Como o push aparece (limites por plataforma)
7. Erros e situações comuns

## 1. Contrato de `create_push_template`

| Campo | Obrigatório | Formato verificado |
|---|---|---|
| `name` | sim | nome do template (texto livre; padrão `<Loja> \| Push <arquétipo> \| <etapa ou data>`) |
| `title` | sim | título do push (esta skill: ≤ 40 caracteres) |
| `body` | sim | corpo (esta skill: ≤ 90 caracteres), placeholders `{{1}}` opcionais |
| `bodyVariables` | não | array; `[]` ou omitido sem variável |
| `url` | não | URL de destino do toque |
| `icon` | não | URL do ícone |
| `badge` | não | URL do badge |

Saída: `{ pushNotificationTemplateId }`. Nenhum campo de imagem grande, som, ações (botões), TTL ou agendamento.

## 2. `bodyVariables`

Shape persistido (lido de `list_push_templates`):

```js
[{ type: "customerFirstName", example: "Maria", order: 1, fallback: null },
 { type: "cartLink", example: "https://exemplo.com/carrinho", order: 2, fallback: null }]
```

Na criação envie `{ order, type, example }`; `cdp` exige `metadata: { fieldApiName }` (regra geral do MCP para templates). Não há `fallback`: escreva o corpo para o nome faltar.

| `type` | Estado |
|---|---|
| `customerFirstName` | visto em push real; só se couber nos 90 |
| `cartLink` | visto **no corpo** de push real (o link aparece como texto, inútil num push); na `url` não verificado |
| `cdp` | aceito pelo contrato geral; não visto em push |
| demais (`platformOrderId`, `orderTrackingLink`...) | existem em WhatsApp; não verificados em push |
| `unknown` | evite |

Placeholders nomeados (`{{nome_loja}}`, `{{cupom_valor}}`) aparecem em templates padrão da plataforma para visitantes anônimos, mas não estão no contrato do MCP; não os use.

## 3. Ícone, badge e imagem

- `icon`: URL pública `https://`, PNG ou JPG, quadrado, 192×192 ou maior, fundo sólido. É o logo da loja (do kit de marca). Os templates existentes usam URLs do CDN da Adstart (`adstart-cdn.s3.sa-east-1.amazonaws.com`), hospedadas pela interface; qualquer URL pública serve, inclusive o logo do site.
- `badge`: URL pública de um PNG monocromático (branco sobre transparente), 96×96; o Android o mostra na barra de status. Opcional, mas sem ele o navegador usa um ícone genérico. **Não verificado se persiste**: `list_push_templates` não devolve `badge`; confira após criar lendo o template de volta e, se não voltar, registre a pendência.
- Imagem grande: `list_push_templates` devolve `imageUrl`, mas `create_push_template` não o aceita; só pela interface.

Sem URL pública, pergunte ao usuário; o MCP não faz upload.

## 4. Templates existentes

```js
const r = await tools.call_tool({ capabilityId: "list_push_templates", input: {} });
const all = r.pushNotificationTemplates || [];
return { total: all.length, templates: all.map(t => ({ id: t.id, name: t.name, title: t.title, titleLen: (t.title || "").length, bodyLen: (t.body || "").length, url: t.url, icon: t.icon, imageUrl: t.imageUrl, vars: (t.bodyVariables || []).map(v => v.type), updatedAt: t.updatedAt })) };
```

Campos: `id`, `name`, `title`, `body`, `bodyVariables`, `url`, `icon`, `imageUrl`, `createdAt`, `updatedAt`. Sem paginação. Muitos templates de uma conta são padrões da plataforma ("(Visitantes Anônimos) ...") com `url` de exemplo (`seulinkaqui.com.br`): não os reaproveite.

## 5. Criar

Só com pedido explícito. Conte título e corpo antes.

```js
const title = "15% off até domingo", body = "Use o cupom VERAO15 em toda a loja. Vale até 19 out, 23h59.";
const r = await tools.call_tool({ capabilityId: "create_push_template", input: {
  name: "Casa Verde | Push Promoção | Reforço D0",
  title, body,
  bodyVariables: [],
  url: "https://casaverde.com.br/verao?utm_source=push&utm_medium=crm&utm_campaign=semana-do-verao&utm_content=reforco-d0",
  icon: "https://casaverde.com.br/logo-192.png",
  badge: "https://casaverde.com.br/badge-96.png"
}});
return { pushNotificationTemplateId: r.pushNotificationTemplateId, titleLen: title.length, bodyLen: body.length };
```

Depois, leia o template de volta (`list_push_templates` filtrando pelo id) e confira `url`, `icon` e se `badge` voltou. Não repita após erro ou timeout sem antes listar pelo `name`. Não há `update_*` nem `delete_*`.

## 6. Como o push aparece (limites por plataforma)

Os 40/90 desta skill são o menor denominador do que cada plataforma mostra sem cortar (valores de referência, não verificáveis pelo MCP):

| Plataforma | Título visível | Corpo visível | Ícone | Badge |
|---|---|---|---|---|
| Android (Chrome) | ~40 | ~90 na expansão, ~40 recolhido | sim | sim (barra de status) |
| iOS (Safari, site instalado) | ~40 | ~90 | ícone do site | não |
| Windows (Chrome/Edge) | ~40 | ~120 | sim | não |
| macOS (Chrome/Safari) | ~35 | ~70 | sim | não |

Ponha a informação decisiva nos primeiros 40 caracteres do corpo. Emoji conta como 2 em algumas plataformas.

## 7. Erros e situações comuns

| Sintoma | Causa provável | Correção |
|---|---|---|
| validação de `bodyVariables` | placeholder sem item, `order` fora de ordem, `cdp` sem `metadata.fieldApiName` | um item por `{{n}}` |
| push aparece sem ícone | `icon` não público, SVG, ou bloqueado por CORS | PNG/JPG em URL pública; testar em janela anônima |
| texto cortado | título > 40 ou corpo > 90 | recontar com exemplos |
| toque não abre a página certa | `url` vazia (o navegador abre a home) ou sem `https://` | URL completa com UTM |
| base pequena / sem entregas | só quem aceitou push recebe; navegadores inativos não entregam | push nunca é a única peça |
| `BACKEND_UNAVAILABLE` na criação | timeout | `list_push_templates` filtrando pelo `name` antes de repetir |
