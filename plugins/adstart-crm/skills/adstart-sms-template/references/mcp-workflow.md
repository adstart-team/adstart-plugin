# Fluxo no MCP para templates de SMS

Todas as chamadas passam por `execute` do MCP da Adstart (Code Mode) com o `businessId` da loja escolhida: `await tools.call_tool({ capabilityId, input })` e `return` só do que vai ler. Conferido com `get_schema` (detail `full`) e `list_sms_templates` em 16 out 2026 numa conta de teste.

## Sumário

1. Contrato de `create_sms_template`
2. `bodyVariables`
3. Templates existentes
4. Criar
5. O que o MCP não oferece
6. Contagem e encoding
7. Erros e situações comuns

## 1. Contrato de `create_sms_template`

| Campo | Obrigatório | Formato verificado |
|---|---|---|
| `name` | sim | nome do template (texto livre; padrão desta skill `<Loja> \| SMS <arquétipo> \| <etapa ou data>`) |
| `body` | sim | corpo do SMS, placeholders `{{1}}`, `{{2}}` |
| `bodyVariables` | sim | array; `[]` quando não há variável |

Saída: `{ smsTemplateId }`. Não há campo de remetente, encoding, agendamento, categoria ou opt-out. O schema diz apenas "Variáveis de tipo cdp exigem metadata.fieldApiName".

## 2. `bodyVariables`

Shape persistido (lido de `list_sms_templates`):

```js
[{ type: "customerFirstName", example: "Joao", order: 1, fallback: null, metadata: null }]
```

Na criação envie `{ order, type, example }` e, para `cdp`, `metadata: { fieldApiName }`. `order` começa em 1 e segue os placeholders.

| `type` | Estado em 16 out 2026 |
|---|---|
| `customerFirstName` | visto em templates reais de SMS; use com `example` curto ("Maria") |
| `cdp` | aceito pelo schema com `metadata.fieldApiName`; não visto em template de SMS |
| `cartLink`, `platformOrderId`, `orderTrackingLink`, `paymentLink`, `invoiceLink` | existem no contrato de WhatsApp e push; **não verificados em SMS**. Um template de SMS da conta escreve `link_carrinho` literal no lugar do link, sinal de que quem o criou não tinha a variável. Use só se o usuário confirmar que funciona e teste com envio real |
| `unknown` | evite: exige preenchimento humano |

Escreva o body para funcionar com o nome vazio: "Casa Verde: {{1}}, seu carrinho fecha hoje" vira "Casa Verde: , seu carrinho fecha hoje" se o nome faltar e não há `fallback` no contrato. Prefira sem nome; se usar, coloque-o onde a vírgula sobrando não doa ("Casa Verde: seu carrinho fecha hoje, {{1}}.").

## 3. Templates existentes

```js
const r = await tools.call_tool({ capabilityId: "list_sms_templates", input: {} });
const all = r.smsTemplates || [];
return { total: all.length, templates: all.map(t => ({ id: t.id, name: t.name, len: (t.body || "").length, ascii: /^[\x00-\x7F]*$/.test(t.body || ""), vars: (t.bodyVariables || []).map(v => v.type), body: t.body, updatedAt: t.updatedAt })) };
```

Campos: `id`, `name`, `body`, `bodyVariables`, `createdAt`, `updatedAt`. Sem paginação. Use para reaproveitar um template idêntico e para calibrar a voz: os SMS que a loja já enviou mostram o padrão dela (tamanho, se abrem com o nome da loja, se usam acento, como fecham a saída, por exemplo "Para sair, responda SAIR.").

## 4. Criar

Só com pedido explícito. Conte antes (seção 6).

```js
const body = "Casa Verde: ultimas horas. 15% off com o cupom VERAO15 so ate hoje 23h59: https://casaverde.com.br/verao Sair: responda SAIR";
const r = await tools.call_tool({ capabilityId: "create_sms_template", input: {
  name: "Casa Verde | SMS Promoção | Última chamada 19/10",
  body,
  bodyVariables: []
}});
return { smsTemplateId: r.smsTemplateId, length: body.length };
```

Com nome do cliente:

```js
input: { name: "Casa Verde | SMS Carrinho | E3 (72h)", body: "Casa Verde: {{1}}, seu carrinho fecha hoje. Frete gratis acima de R$199 ate 23h59: https://casaverde.com.br/carrinho Sair: responda SAIR", bodyVariables: [{ order: 1, type: "customerFirstName", example: "Maria" }] }
```

Não repita após erro ou timeout sem antes listar pelo `name`. Não há `update_*` nem `delete_*`: um texto errado fica na conta.

## 5. O que o MCP não oferece

Pesquisado com `search` em 16 out 2026 (termos: link curto, encurtador, short url, opt-out, descadastro, SAIR, unsubscribe, consentimento):

| Lacuna | Consequência | Contorno |
|---|---|---|
| Link curto / rastreável | o SMS leva o link real da loja; o clique não é medido | link mais curto do domínio da loja; atribuição por pedidos no prazo (`ecommerce_orders`) ou por UTM se couber nos 160 |
| Gestão de opt-out (resposta SAIR) | a skill não sabe se a loja processa respostas | perguntar ao usuário; sem fluxo confirmado, não prometer |
| Consentimento de SMS na base | `customers` não traz opt-in | a audiência da campanha carrega a condição; registrar no brief |
| Encoding (GSM-7 vs UCS-2) | não dá para saber se acento custa 2 segmentos | sem acento por padrão, e dizer que é precaução |
| Métricas de SMS | `message_campaign_metrics` é email-first | review por pedidos atribuídos |

## 6. Contagem e encoding

Conte o texto **renderizado** (exemplo no lugar do placeholder):

```bash
python3 -c 'import sys; s=sys.argv[1]; print(len(s), "ascii" if all(ord(c)<128 for c in s) else "nao-ascii")' "Casa Verde: Maria, seu carrinho fecha hoje. Frete gratis acima de R$199 ate 23h59: https://casaverde.com.br/carrinho Sair: responda SAIR"
```

Resultado esperado: `136 ascii`. Regras: ≤ 160 e ASCII → 1 segmento GSM-7 (se o backend usar GSM-7; não verificado). Qualquer acento → UCS-2, 70 caracteres por segmento. O nome do cliente deve ser contado com um exemplo realista de 5 a 7 letras; nomes longos ("Maria Fernanda") só entram se o template for preenchido com o primeiro nome, como o tipo `customerFirstName` promete.

Caracteres que **estão** no GSM-7 básico e podem ser usados: letras sem acento, dígitos, espaço, `. , : ; ! ? - / ( ) % $ @ & * + = < > _ #` e as acentuadas `é è ù ì ò à Ç É` (mas não `ç`, `ã`, `õ`, `á`, `í`, `ó`, `ú`, `â`, `ê`, `ô`). `R$` conta como 2. Chaves, colchetes, `~`, `^`, `|`, `€` contam como 2 em GSM-7.

## 7. Erros e situações comuns

| Sintoma | Causa provável | Correção |
|---|---|---|
| validação de `bodyVariables` | placeholder sem item, `order` fora de sequência, `cdp` sem `metadata.fieldApiName` | um item por `{{n}}`, em ordem |
| SMS chegou cortado ou em 2 partes | mais de 160 caracteres ou acento (70) | recontar renderizado; tirar acento |
| link não abre no aparelho | sem `https://` ou encurtador filtrado | link completo do domínio da loja |
| cliente responde SAIR e continua recebendo | fluxo de opt-out não existe na loja | retirar a frase; tratar saída na audiência |
| `BACKEND_UNAVAILABLE` na criação | timeout | `list_sms_templates` filtrando pelo `name` antes de repetir |
