# WhatsApp, SMS e push

Quando ler: para criar, revisar, reaproveitar ou acompanhar a aprovação de uma peça de WhatsApp (template da Meta), SMS ou push de uma campanha. A voz e o método de copy estão em `references/voz-e-copy.md`; a montagem da automação que usa a peça, em `references/jornadas.md`.

Estes três canais produzem **a peça**. A automação (nós, esperas, decisões, ramos) vincula o id depois. Nunca crie automação nem nó junto com a peça sem o usuário pedir.

## 1. Regras comuns

- **Criar só com pedido explícito e confirmação.** Mostre a peça final (texto, contagem, variáveis, botão, destino) e espere o "sim".
- **Não há `update_*` nem `delete_*`** de template de WhatsApp, SMS ou web push pelo MCP. Um erro vira um template novo com outro nome, e o errado fica na conta. O pré-voo é a única chance barata de corrigir. A exceção é o **app push** (seção 4.3): tem update e duplicate, ainda sem delete.
- **Antes de repetir** uma criação após erro ou timeout (`BACKEND_UNAVAILABLE`), liste os templates e procure pelo `name`. Nunca duplique.
- **Primeira criação de um canal numa conta**: comece com um template mínimo e leia de volta para confirmar o contrato.
- **A oferta não muda por canal**: código, valor, validade, prazo e destino idênticos aos do email da campanha (`references/voz-e-copy.md`, seção 12). Sem oferta aprovada, nunca invente cupom, percentual ou data.
- **Voz**: tratamento, assinatura, emoji e vocabulário da seção 4 do `contexto-da-loja`; sem ela, padrão conservador, dito como premissa.
- **Nome sem fallback**: `body_variables` / `bodyVariables` não aceitam `fallback` pelo MCP (os templates existentes mostram `fallback: null`). A frase precisa sobreviver ao nome vazio ("Oi, {{1}}!" vira "Oi, !"). Na dúvida, sem nome.
- **`unknown` nunca** em automação: exige preenchimento humano antes de cada envio e trava a campanha. **`cdp`** exige `metadata: { fieldApiName }`; confirme o api name com `get_custom_object_schema` e só use campo com preenchimento razoável (ver `references/catalogo-e-cdp.md`).
- **Placeholders** `{{1}}`, `{{2}}` sequenciais, um item de variável por placeholder, `order` começando em 1 na ordem do texto.
- **Nada sobre Adstart, IA ou "sistema"**; nada de lead, régua, fluxo, disparo; nada de "Clique aqui", "Não perca", "Imperdível"; nenhum encurtador de terceiros (bit.ly, tinyurl).
- **Vínculo na automação**: `add_message_campaign_flow_node` com `nodeOptions: { whatsappTemplateId }`, `{ smsTemplateId }` ou `{ pushNotificationTemplateId }` (exatamente uma opção, sem campo `type`). Os três canais pedem o nó de decisão `isInBusinessHours` ou uma espera até o horário (ver `references/jornadas.md`).
- **Métricas**: `message_campaign_metrics` é email-first; não traz clique de botão de WhatsApp, clique de SMS nem entrega de push. O resultado desses canais se mede por pedidos atribuídos no prazo ou por UTM no GA4 (ver `references/analises.md`).

### Papel, frequência e supressões

| | WhatsApp | SMS | Push |
|---|---|---|---|
| Papel | alta intenção: carrinho (2º toque), Em risco de alto valor, lançamento para Campeões, última chamada de data forte | só **última chamada** de campanha que já passou por email, e **transacional** | **reforço do mesmo dia** de um email, lembrete de prazo, comportamental leve (carrinho, navegação) |
| Nunca | promoção genérica para a base inteira; peça única; Hibernando | 1ª peça de promoção, navegação, newsletter, reativação de Hibernando | única peça da campanha |
| Frequência | 1 promocional por semana por cliente; 1 por campanha | 1 por semana por cliente | 1 por dia por pessoa |
| Horário | 9h às 20h, nunca domingo de manhã | 9h às 20h, dias úteis e sábado de manhã; nunca domingo nem madrugada | 8h às 21h |
| Consentimento | opt-in de WhatsApp na audiência; sem ele, só carrinho e pós-compra | opt-in de SMS na audiência (`customers` não traz) | só quem aceitou push no navegador |

Supressões em todos: comprou nos últimos 7 dias (ou desde o email da campanha), pedido com problema aberto, reclamação, pediu para sair ou bloqueou, já recebeu o canal no período. Exceção de SMS: última chamada de data de calendário aprovada (saldão, Black Friday) para quem não tem email nem WhatsApp.

## 2. WhatsApp

A mensagem mais cara e mais íntima: a loja paga por conversa, a Meta aprova o texto antes de qualquer envio, e um cliente que bloqueia derruba a nota de qualidade do número e o limite diário de conversas da loja inteira. Se o usuário quer WhatsApp como peça única de promoção para a base, questione custo e bloqueio.

### 2.1 Catálogo e templates existentes

Na primeira vez na conversa, leia o catálogo. Ele é a fonte da verdade: se listar tipo de variável, botão ou mídia que esta referência não tem, o catálogo manda.

```js
const c = await tools.call_tool({ capabilityId: "get_whatsapp_template_creation_catalog", input: { detailLevel: "full" } });
return { fields: c.creationRequestContract.fields.map(f => ({ name: f.name, required: f.required, options: f.options })), rules: c.creationRequestContract.rules, variables: c.bodyVariables.map(v => v.value), buttons: c.buttons.map(b => b.value), media: c.media.map(m => m.value), statuses: c.lifecycle.statuses };
```

`section` aceita `overview`, `bodyVariables`, `buttons`, `media` ou `lifecycle`. A resposta `full` tem ~8 KB.

```js
const all = (await tools.call_tool({ capabilityId: "list_whatsapp_templates", input: {} })).whatsappMessageTemplates || [];
const byStatus = {}; for (const t of all) byStatus[t.templateStatus] = (byStatus[t.templateStatus] || 0) + 1;
return { total: all.length, byStatus, approved: all.filter(t => t.templateStatus === "approved").map(t => ({ id: t.id, name: t.name, category: t.templateCategory, vars: (t.bodyVariables || []).map(v => v.type), buttons: (t.buttons || []).map(b => b.text), body: String(t.body || "").slice(0, 200) })) };
```

Sem paginação. Filtros opcionais: `templateVariablesToFilter` (string com vírgulas) e `templatesWithUnknownVariablesOnly: true` (acha templates que dependem de preenchimento humano). **Reaproveite** um `approved` com mesmo arquétipo, mesma oferta e mesmos tipos de variável: cada criação entra numa fila da Meta de minutos a dias, e o nome tem de ser único. Se só o cupom ou a data mudam, é template novo (o texto aprovado é imutável); quando a estratégia permitir, escreva a oferta de um jeito que dure ("seu cupom de boas-vindas", com o código numa variável `cdp` ou no botão).

### 2.2 Contrato de `create_whatsapp_template_request`

| Campo | Obrig. | Formato |
|---|---|---|
| `name` | sim | `snake_case` único no business, só `a-z`, `0-9`, `_`: `loja_arquetipo_etapa_aaaa_mm` (`loja_carrinho_e2_2026_10`). Não dá para renomear nem apagar |
| `body` | sim | texto com `{{1}}`, `{{2}}` sequenciais; aceita `*negrito*`, `_itálico_` e `\n` |
| `template_category` | sim | `marketing`, `utility` ou `authentication` |
| `body_variables` | sim | um item por placeholder: `{ order, type, example, metadata? }` |
| `buttons` | sim | `[]` sem botão; `{ text, static: { url } }` ou `{ text, dynamic: { type, order } }` |
| `message_campaign_name` | não | nome da campanha; vira `utm_campaign` dos botões estáticos |
| `static_file_data` | não | `{ url, file_id, file_type: "image" \| "video" \| "document", file_name? }`; `document` exige `file_name` terminado em `.pdf` |
| `generated_video_config` | não | `{ subtitle, video_file_id, voice_id, video_file_url }`, só com vídeo já gerado na plataforma |

Saída: `{ requestId, status }` (inicial `queued`). Negrito uma vez (a loja ou a oferta), nunca em frases inteiras.

### 2.3 Variáveis

| `type` | Preenche | `example` | Uso |
|---|---|---|---|
| `customerFirstName` | primeiro nome | Maria | o mais usado; frase que sobrevive vazia |
| `platformOrderId` | id do pedido | 12345 | `utility` pós-compra |
| `orderTrackingLink` | link de rastreio | https://loja.com/rastreio/123 | prefira botão dinâmico |
| `paymentLink` | link de pagamento | https://loja.com/pagar/123 | prefira botão dinâmico |
| `invoiceLink` | boleto/fatura | https://loja.com/fatura/123 | prefira botão dinâmico |
| `cartLink` | carrinho aberto | https://loja.com/carrinho | prefira botão dinâmico ao placeholder no corpo |
| `cdp` | campo da CDP (nome do pet, categoria favorita) | Vestidos | `metadata: { fieldApiName }` obrigatório |
| `unknown` | nada | — | evitar |

### 2.4 Botões

| Tipo | Formato | Quando |
|---|---|---|
| estático | `{ text: "Ver a coleção", static: { url: "https://{site}/{colecao}" } }` | coleção, landing, home, ajuda |
| `cartLink` | `{ text: "Finalizar compra", dynamic: { type: "cartLink", order: 1 } }` | carrinho abandonado |
| `paymentLink` | `{ text: "Pagar agora", dynamic: { type: "paymentLink", order: 1 } }` | pagamento pendente |
| `orderTrackingLink` | `{ text: "Rastrear pedido", dynamic: { type: "orderTrackingLink", order: 1 } }` | pós-compra |
| `invoiceLink` | `{ text: "Ver boleto", dynamic: { type: "invoiceLink", order: 1 } }` | boleto/fatura |

O `order` do botão dinâmico é independente do das `body_variables`. O backend acrescenta às URLs estáticas `utm_source`, `utm_medium=whatsapp`, `utm_campaign` (de `message_campaign_name`) e `utm_content` (do `name`): **não escreva UTM à mão** (duplica). Um botão por template: a Meta aceita até 2 de URL, mas dois destinos dividem o clique. Texto do botão: verbo + objeto, 2 a 3 palavras, até 25 caracteres.

### 2.5 Mídia de header

Não há upload pelo MCP: `file_id` e `url` vêm de arquivo já hospedado na plataforma (URLs em `adstart-cdn.s3.sa-east-1.amazonaws.com`). Sem `file_id`, crie sem header e registre a pendência. Imagem horizontal da loja para promoção e lançamento, sem texto promocional em caixa alta; `.pdf` para catálogo; vídeo só se já existir.

### 2.6 Categoria

| Categoria | Serve para | Nunca |
|---|---|---|
| `marketing` | tudo com oferta, cupom, lembrete comercial, lançamento, boas-vindas, reativação, carrinho. É o padrão de CRM | — |
| `utility` | atualização de algo que o cliente já tem: pagamento confirmado, envio, rastreio, boleto a vencer, troca aprovada | qualquer frase promocional ou cross-sell: a Meta recategoriza (muda o preço) ou rejeita |
| `authentication` | código de verificação | CRM, sempre |

Se a plataforma da loja já manda a notificação transacional, não duplique.

### 2.7 Escrever

1. **A loja na primeira linha**: "{Loja}:" ou "Oi, {{1}}! Aqui é {Atendente}, da {Loja}." O cliente decide em 2 segundos se é spam. Pessoa só se a seção 4 a confirmou.
2. **Uma frase com o motivo** (o que ficou no carrinho, o que chegou, o que vence).
3. **A oferta com o prazo**, se houver. Um incentivo só.
4. **Uma pergunta curta ou um botão**, nunca os dois, nunca dois botões. A pergunta ("Quer que eu separe?") abre conversa e converte mais se a loja tem atendimento; o botão fecha a venda sem atendente.
5. **Saída honesta** quando couber ("Se preferir, é só ignorar"): reduz bloqueio.

Até 6 linhas (~400 caracteres; a Meta aceita 1.024). Link do carrinho no botão dinâmico, não no corpo. Emoji só se a voz usa, no máximo 2. O rodapé de opt-out ("Para não receber mais mensagens responda com 'Desinscrever'") o backend acrescenta: não escreva outro; confira com `get_whatsapp_template` depois de criar.

### 2.8 O que a Meta rejeita

A rejeição chega só como `templateStatus: rejected`, sem motivo. O pré-voo é humano.

- **Placeholder no início ou no fim do body**: "{{1}}, seu carrinho está aqui" e "Finalize aqui: {{2}}" são os erros mais comuns.
- **Placeholders consecutivos** (`{{1}} {{2}}`) ou texto que é quase só variável.
- **Numeração fora de ordem ou repetida** (`{{1}}`, `{{3}}`).
- **Caixa alta, "!!!", "$$$", sequência de emoji**. Código de cupom em maiúsculas (PROMO15) é aceito; "GRÁTIS", "ÚLTIMA CHANCE" não.
- **Conteúdo proibido**: bebida alcoólica, tabaco, suplemento com promessa de saúde, armas, jogos de azar, pedido de dado sensível, link encurtado.
- **Texto vago** ("Olá, temos novidades. Clique aqui."): tem de ficar claro quem envia e por quê.
- **Erros de gramática e ortografia.**
- **Exemplos irreais**: os `example` entram na revisão. Use nome próprio, URL completa da loja com `https://`, id numérico, categoria real. "teste", "xxx", "link" ou URL de outro domínio levam a rejeição.
- **Categoria incompatível** com o texto.

### 2.9 O que o cliente bloqueia

Bloqueio é pior que rejeição. Mensagem sem a loja na primeira linha; "Olá! Temos uma oferta especial para você"; dois WhatsApps na mesma semana (limiar observado no varejo brasileiro); promoção genérica para quem não tem alta intenção; urgência sem data ("últimas unidades", "por tempo limitado"); negrito em parágrafo inteiro; pergunta e botão juntos.

### 2.10 Ciclo: request → template → status → nó

```js
const req = await tools.call_tool({ capabilityId: "create_whatsapp_template_request", input: {
  name: "loja_carrinho_e2_2026_10",
  body: "Oi, {{1}}! Aqui é {Atendente}, da {Loja}.\nSeu carrinho continua guardado, com frete grátis acima de R$ 199.\nQuer que eu finalize para você? É só tocar no botão.",
  template_category: "marketing",
  body_variables: [{ order: 1, type: "customerFirstName", example: "Maria" }],
  buttons: [{ text: "Finalizar compra", dynamic: { type: "cartLink", order: 1 } }],
  message_campaign_name: "{Loja} | Carrinho abandonado"
}});
// a request anda queued → processing → completed | failed; sem sleep, laço curto no mesmo execute
let r = { status: req.status };
for (let i = 0; i < 20 && !["completed", "failed"].includes(r.status); i++)
  r = await tools.call_tool({ capabilityId: "get_whatsapp_template_request", input: { requestId: req.requestId } });
return { requestId: req.requestId, status: r.status, templateId: r.whatsappMessageTemplateId, message: r.message };
```

```js
const t = (await tools.call_tool({ capabilityId: "get_whatsapp_template", input: { whatsappMessageTemplateId: "ID" } })).whatsappMessageTemplate;
return { id: t.id, name: t.name, templateStatus: t.templateStatus, category: t.templateCategory, vars: t.bodyVariables, buttons: t.buttons, footer: t.footer, media: t.staticFileData };
```

Request `completed` quer dizer que o template existe na Adstart. **Só `approved` envia**, e quem decide é a Meta, em minutos a dias. Consulte o status 2 ou 3 vezes ao longo da conversa, sem loop longo; depois entregue o id e diga: "a automação só pode ser ativada quando o status for `approved`; peça para eu conferir o status quando quiser".

| `templateStatus` | Significado | Ação |
|---|---|---|
| `pending` | na fila da Meta | aguardar; mais de 24 h é fila ou revisão manual, não crie duplicata |
| `approved` | pode enviar | vincular no nó |
| `rejected` | fora das regras | corrigir pela seção 2.8 e criar com **outro** `name` |
| `paused`, `disabled` | qualidade baixa (bloqueios) | não reativar sem rever texto e audiência |
| `inAppeal` | em recurso | aguardar |
| `limitExceeded` | limite de templates da conta na Meta | reaproveitar ou excluir na interface |
| `pendingDeletion`, `deleted` | apagado na interface | a exclusão só existe lá |

| Sintoma | Causa | Correção |
|---|---|---|
| request `failed` sobre variável | placeholder sem item, `order` fora de sequência, `cdp` sem `fieldApiName` | recontar; um item por `{{n}}` |
| request `failed` sobre nome | nome repetido ou fora de `snake_case` | novo nome com etapa e data |
| UTM duplicada no botão | UTM escrita à mão | URL limpa |

### 2.11 Pré-voo de WhatsApp

- [ ] Loja (e pessoa, se confirmada) na 1ª linha; até 6 linhas, uma ideia por linha
- [ ] Oferta, cupom e prazo iguais ao email da campanha
- [ ] Nenhum placeholder nas pontas nem consecutivo; numeração 1, 2, 3; um item por placeholder, tipo conhecido, exemplo realista
- [ ] Frase sobrevive ao nome vazio
- [ ] Sem caixa alta além de cupom; sem "!!!"
- [ ] `marketing` se há qualquer oferta; `utility` só informativo puro
- [ ] Uma pergunta ou um botão; botão verbo + objeto; URL estática limpa, da loja, que abre
- [ ] Nome técnico com loja, arquétipo, etapa e data
- [ ] Avisado: o nó exige `isInBusinessHours`, supressões e opt-in na audiência

Ao criar, relate: id, nome técnico, categoria, body final, variáveis com tipo, botão, `templateStatus` e pendências (mídia, aprovação).

## 3. SMS

O canal mais curto e mais intrusivo: 160 caracteres, sem imagem nem botão, lido em 3 segundos na tela bloqueada, cobrado por segmento. Converte quando diz quem, o quê, até quando e onde numa linha; queima a base quando vira promoção semanal. Pedido fora dos dois papéis (seção 1): diga por que não e proponha email ou push.

### 3.1 Contrato e leitura

`create_sms_template`: `name` (texto livre, padrão `Loja | SMS arquétipo | etapa ou data`), `body` (com `{{1}}`), `bodyVariables` (array, `[]` sem variável). Saída `{ smsTemplateId }`. Não há campo de remetente, encoding, agendamento, categoria ou opt-out. Leia `get_schema` de `create_sms_template` na primeira vez: o contrato pode ganhar campos.

```js
const all = (await tools.call_tool({ capabilityId: "list_sms_templates", input: {} })).smsTemplates || [];
return all.map(t => ({ id: t.id, name: t.name, len: String(t.body || "").length, ascii: /^[\x00-\x7F]*$/.test(t.body || ""), vars: (t.bodyVariables || []).map(v => v.type), body: t.body }));
```

Serve para reaproveitar e para ver o padrão da loja (acento, abertura com o nome, como fecha a saída).

**Variáveis**: shape persistido `{ type, example, order, fallback: null, metadata: null }`. Só `customerFirstName` foi visto em SMS real. `cartLink`, `platformOrderId`, `orderTrackingLink`, `paymentLink`, `invoiceLink` existem no WhatsApp mas **não estão verificados em SMS** (um template real escreve `link_carrinho` literal no lugar do link): use só se o usuário confirmar que já funcionam na conta e teste com envio real. O nome raramente compensa os 6 caracteres; se usar, ponha onde a vírgula sobrando não doa ("{Loja}: seu carrinho fecha hoje, {{1}}.").

### 3.2 Escrever

Ordem fixa, a ordem em que a tela corta:

1. **"Loja:"**: o número é um shortcode anônimo; sem a loja, é spam.
2. **O fato e a oferta** numa frase: "15% off com o cupom PROMO15".
3. **O prazo**: "ate hoje 23h59", "ate 20/10".
4. **Um link**, `https://`, domínio da loja, o mais curto que exista. O MCP não tem encurtador nem rastreio de clique de SMS; encurtador de terceiros é filtrado pela operadora. UTM só se couber nos 160; senão, avise que a atribuição fica por pedidos no prazo.
5. **"Sair: responda SAIR"** (20 caracteres com o espaço) **só se a loja tem o fluxo de resposta configurado**: pergunte, o MCP não mostra. Prometer saída que não funciona leva a reclamação à operadora.

Regras:

- **Até 160 caracteres contados com o exemplo no lugar da variável** ("Maria"). Acima, a operadora divide em 2 segmentos (custo dobra) ou corta.
- **Sem acento nem cedilha**: GSM-7 não tem ã, õ, á, í, ó, ú, â, ê, ô, ç, ü; um deles força UCS-2 e o limite cai para 70. O encoding do backend não está verificado; os SMS existentes nas contas são sem acento. Diga ao usuário que é precaução.
- Cabem no GSM-7 básico: letras sem acento, dígitos, espaço, `. , : ; ! ? - / ( ) % $ @ & * + = _ #` e `é è ù ì ò à Ç É`. Contam 2: chaves, colchetes, `~`, `^`, `|`, `€`.
- Sem emoji (mesmo motivo), sem caixa alta além do cupom, sem "!!!" nem "GRATIS".
- Sem emoji mesmo que a voz use emoji em outros canais.

Conte antes de mostrar, no sandbox:

```python
s = "{Loja}: Maria, seu carrinho fecha hoje. Frete gratis acima de R$199 ate 23h59: https://{site}/carrinho Sair: responda SAIR"
print(len(s), "ascii" if s.isascii() else "NAO-ASCII")  # conta o texto real, já com nome e link da loja
```

### 3.3 Criar

```js
const body = "{Loja}: ultimas horas. 15% off com o cupom PROMO15 so ate hoje 23h59: https://{site}/{campanha} Sair: responda SAIR";
const r = await tools.call_tool({ capabilityId: "create_sms_template", input: { name: "{Loja} | SMS Promoção | Última chamada 19/10", body, bodyVariables: [] } });
return { smsTemplateId: r.smsTemplateId, length: body.length };
```

Com nome: `bodyVariables: [{ order: 1, type: "customerFirstName", example: "Maria" }]`. Relate: id, nome, body, contagem, ASCII ou não, variáveis, pendências (fluxo de SAIR, UTM).

| Sintoma | Causa | Correção |
|---|---|---|
| chegou em 2 partes ou cortado | mais de 160, ou acento (70) | recontar renderizado; tirar acento |
| link não abre | sem `https://` ou encurtador filtrado | link completo da loja |
| cliente responde SAIR e continua recebendo | a loja não tem o fluxo | tirar a frase; tratar saída na audiência |

## 4. Push

Dois canais: **web push** (navegador, seções 4.1 e 4.2) e **app push** (aplicativo da loja, seção 4.3). Contratos, limites e capabilities diferentes; não troque um pelo outro.

A peça mais efêmera: ícone, título e uma linha, por alguns segundos. Não convence; **lembra** quem o email do mesmo dia já convenceu. O melhor uso é o email às 9h e o push entre 12h e 19h para quem está na audiência e aceitou push. A base de push é uma fração da de email e a entrega não é confirmada.

### 4.1 Contrato

`create_push_template`: obrigatórios `name` (`Loja | Push arquétipo | etapa ou data`), `title`, `body`; opcionais `bodyVariables`, `url`, `icon`, `badge`. Saída `{ pushNotificationTemplateId }`. Sem campo de imagem grande, som, botões, TTL ou agendamento.

- **Título ≤ 40**: a promessa ou o fato, no espírito do assunto do email. Sem "Olá", sem o nome da loja (o ícone assina), sem ponto final.
- **Corpo ≤ 90**: a segunda informação (cupom, prazo, objeção removida). Uma frase, no máximo duas curtas. **Sem link no corpo**: o toque abre a `url`. Informação decisiva nos primeiros 40 caracteres.
- **`url`**: a página mais específica, com UTM `?utm_source=push&utm_medium=crm&utm_campaign=slug-da-campanha&utm_content=etapa`. O backend não acrescenta UTM em push. Sem `url`, o toque abre a home. Link dinâmico de carrinho na `url` não está verificado: use a URL fixa do carrinho da loja.
- **`icon`**: URL pública `https://`, PNG ou JPG, quadrado, 192×192 ou mais, fundo sólido; o logo da loja, igual em todos os templates. SVG ou URL bloqueada aparece sem ícone.
- **`badge`**: PNG monocromático branco sobre transparente, 96×96, barra de status do Android; sem ele, sino genérico. `list_push_templates` não devolve `badge`: leia de volta e, se não voltar, registre a pendência.
- Acento permitido (UTF-8). Emoji só se a voz usa: um, no início do título (conta 2 em algumas plataformas). Sem nome, a não ser que caiba e a frase sobreviva vazia.
- Variáveis vistas em push real: `customerFirstName` e `cartLink` (este no corpo, inútil como texto). `imageUrl` aparece na leitura, mas não é campo de entrada: imagem grande só pela interface.

| Plataforma | Título visível | Corpo visível | Badge |
|---|---|---|---|
| Android (Chrome) | ~40 | ~90 expandido, ~40 recolhido | sim |
| iOS (Safari, site instalado) | ~40 | ~90 | não |
| Windows | ~40 | ~120 | não |
| macOS | ~35 | ~70 | não |

### 4.2 Ler e criar

```js
const all = (await tools.call_tool({ capabilityId: "list_push_templates", input: {} })).pushNotificationTemplates || [];
return all.map(t => ({ id: t.id, name: t.name, title: t.title, titleLen: String(t.title || "").length, bodyLen: String(t.body || "").length, url: t.url, icon: t.icon, vars: (t.bodyVariables || []).map(v => v.type) }));
```

Templates padrão da plataforma ("(Visitantes Anônimos) ...", placeholders `{{nome_loja}}`, `{{cupom_valor}}`, `url` de exemplo `seulinkaqui.com.br`) não são do contrato: não reaproveite nem imite. Use os da loja para achar o ícone já usado.

```js
const title = "15% off até domingo", body = "Use o cupom PROMO15 em toda a loja. Vale até 19 out, 23h59.";
const r = await tools.call_tool({ capabilityId: "create_push_template", input: {
  name: "{Loja} | Push Promoção | Reforço D0", title, body, bodyVariables: [],
  url: "https://{site}/{campanha}?utm_source=push&utm_medium=crm&utm_campaign={campanha}&utm_content=reforco-d0",
  icon: "https://{site}/logo-192.png", badge: "https://{site}/badge-96.png" }});
return { id: r.pushNotificationTemplateId, titleLen: title.length, bodyLen: body.length };
```

Relate: id, nome, título e corpo com contagens, URL, ícone e badge, pendências.

### 4.3 App push (aplicativo da loja)

Para loja com app próprio (flag `FIREBASE_CONFIGURATION`). Outro canal, com outro contrato: no app o push pode ter imagem, texto longo e destino dentro do app. As capabilities são `list_app_push_templates`, `get_app_push_template`, `create_app_push_template`, `update_app_push_template` e `duplicate_app_push_template`. **Nenhuma envia push, nem de teste.** O template não vira nó de campanha pelo MCP: a ligação na automação é na interface (`jornadas.md`, seção 5).

`create_app_push_template`: `name`, `title` (até 100), `body` (até 1000), `variables[]` opcional (`{ type: "customerFirstName" | "cartLink" | "cdp", example, order, fallback?, metadata? }`), `imageUrl` (https) e `destination` (URL aberta no toque). Saída `appPushTemplate` com o id.

- **Título ≤ 45 na prática**, mesmo aceitando 100: iOS e Android cortam a primeira linha. **Corpo ≤ 120** visível recolhido; o resto aparece só ao expandir. Decisivo nos primeiros 60 caracteres.
- **Aqui o nome tem `fallback`**: `{ type: "customerFirstName", example: "Ana", order: 1, fallback: "" }` com a frase sobrevivendo ao vazio, ou um fallback neutro ("Oi"). É o único canal em que o MCP aceita fallback.
- **`destination`**: a tela mais específica. Pergunte uma vez se o app abre links do site (universal link / app link) ou tem esquema próprio (`{loja}://produto/123`); sem resposta, use a URL do site com UTM (`utm_source=app_push&utm_medium=crm&utm_campaign=...&utm_content=...`) e registre a pendência. Sem `destination`, o toque abre o app na home.
- **`imageUrl`**: horizontal 2:1 (1024×512), PNG ou JPG, https, sem texto essencial na imagem (cortada em alguns aparelhos).
- **Voz e frequência** iguais às do web push; o app tem a base mais quente da loja (já instalou): é onde cabe acesso antecipado e lembrete de VIP, não promoção de base inteira.

Ler e criar:

```js
const all = (await tools.call_tool({ capabilityId: "list_app_push_templates", input: {} })).appPushTemplates || [];
return all.map(t => ({ id: t.id, name: t.name, title: t.title, titleLen: String(t.title || "").length, bodyLen: String(t.body || "").length, destination: t.destination, image: !!t.imageUrl }));
```

```js
const r = await tools.call_tool({ capabilityId: "create_app_push_template", input: {
  name: "{Loja} | App push Carrinho | E1 (2h)", title: "Seu carrinho ainda está aqui",
  body: "{{1}}, os itens que você escolheu continuam separados. Frete grátis acima de R$ 199.",
  variables: [{ type: "customerFirstName", example: "Ana", order: 1, fallback: "Oi" }],
  imageUrl: null, destination: "https://{site}/carrinho?utm_source=app_push&utm_medium=crm&utm_campaign=carrinho&utm_content=e1" } });
return r.appPushTemplate;
```

Confira na primeira criação da conta se o placeholder é `{{1}}` como nos outros canais (leia de volta com `get_app_push_template`).

**Atualizar** substitui tudo: leia com `get_app_push_template` e reenvie `name`, `title`, `body`, `variables`, `imageUrl` e `destination` completos; o que faltar fica vazio. Template usado em campanha ativa (lista mostra o uso): mudar o texto muda o que sai amanhã; para variante de teste, `duplicate_app_push_template` com outro nome e edite a cópia.

## 5. Modelos por objetivo

Exemplos com marcadores: `{Loja}` é o nome da loja, `{site}` o domínio e `{Atendente}` a pessoa que assina (só se a seção 4 do contexto confirmar). Oferta, cupom, prazo e links são ilustrativos: **vêm da oferta aprovada**, nunca daqui. As contagens de caracteres foram feitas com um nome de loja de 10 letras e um domínio de 16: conte sempre de novo com o texto real. Contagens de SMS com "Sair: responda SAIR" (tire 20 sem o fluxo). As posições (24 h, 72 h, entrega + 7) são o padrão; o tipo de operação e o dado da loja mudam o quando (`estrategia.md`, seção 8.1).

### 5.1 WhatsApp (todos `marketing`, salvo indicação)

**Carrinho** (2º toque, 24 h depois do email se o carrinho segue aberto; sem cupom no 1º WhatsApp). Var. 1 `customerFirstName`; botão `cartLink` "Finalizar compra".
```
Oi, {{1}}! Aqui é {Atendente}, da {Loja}.
Seu carrinho continua guardado, com frete grátis acima de R$ 199.
Se quiser, finalizo para você: é só tocar no botão.
Qualquer dúvida de tamanho ou prazo, me responde por aqui.
```
Variante com pergunta e `buttons: []`: 3ª linha "Quer que eu separe no seu tamanho?". Toque seguinte com incentivo aprovado: "Para fechar hoje, o cupom VOLTA10 dá 10% até 23h59."

**Boas-vindas** (dia seguinte ao email, só com opt-in no cadastro). Botão estático "Ver a loja" ou nenhum.
```
Oi, {{1}}! {Atendente} aqui, da {Loja}. Que bom ter você por perto.
Para a primeira compra, o cupom BEMVINDA10 dá 10% até 20 out.
Se quiser uma dica do que mais sai por aqui, me responde "dica".
```
Sem cupom: 2ª linha vira a promessa da marca ("Tudo aqui é feito em pequenos lotes, com troca grátis em 30 dias").

**Promoção** (última chamada, só alta intenção: Em risco de alto valor, clicou e não comprou). Sem variável; botão estático "Usar o cupom".
```
{Loja}: a {Campanha} termina hoje.
15% off em toda a loja com o cupom PROMO15, até 23h59.
Frete grátis acima de R$ 199 e troca em 30 dias, como sempre.
Se já comprou, pode ignorar esta mensagem.
```

**Lançamento** (D0 para Campeões e Fiéis; o acesso antecipado é a oferta). Botão "Ver a coleção" **ou** a pergunta final.
```
Oi, {{1}}! {Atendente}, da {Loja}.
Chegou a linha {Nome}, e você vê antes de todo mundo: só amanhã ela entra no site.
São 6 peças em algodão orgânico, de R$ 149 a R$ 289.
Quer que eu reserve alguma no seu tamanho?
```

**Recompra** (fim do ciclo de recompra, para Fiéis; só consumível de ciclo curto e ticket relevante). Var. 2 opcional `cdp` (`favorite_category`, exemplo "{Categoria}") no lugar de "{produto}". Sem botão (a pergunta converte) ou "Repor agora".
```
Oi, {{1}}! {Atendente}, da {Loja}.
Seu {produto} costuma durar uns 30 dias, então deve estar perto de acabar.
Reponho com frete grátis até sexta, 25 out, sem cupom nem pegadinha.
Quer o mesmo moído ou prefere em grão desta vez?
```

**Reativação** (toque único para Em risco de alto valor, depois do email; Hibernando só email). Botão "Ver o que mudou".
```
Oi, {{1}}! {Atendente}, da {Loja}. Faz um tempo, né?
Muita coisa mudou: nova coleção, troca grátis e entrega em 2 dias para SP.
Para voltar, o cupom VOLTEI20 dá 20% até 25 out.
Se não fizer sentido agora, tudo bem, é só ignorar.
```

**Pós-compra**. Rastreio (`utility`, zero oferta; var. 1 `platformOrderId`; botão `orderTrackingLink` "Rastrear pedido"):
```
{Loja}: seu pedido {{1}} saiu para entrega.
Acompanhe pelo botão abaixo. Se precisar de algo, é só responder.
```
Pagamento pendente (`utility`; botão `paymentLink` "Pagar agora" ou `invoiceLink` "Ver boleto"):
```
{Loja}: seu pedido {{1}} está reservado, mas o pagamento ainda não entrou.
O link abaixo vale até amanhã, 23h59. Depois disso, o estoque é liberado.
```
Avaliação (entrega + 7, no lugar do email de avaliação para quem tem opt-in; `marketing`; botão "Avaliar"):
```
Oi, {{1}}! {Atendente}, da {Loja}.
Seu pedido chegou há alguns dias. Como está sendo usar?
Sua avaliação ajuda a próxima pessoa a escolher, e leva 1 minuto.
```

**Navegação**: em geral não use WhatsApp. Se a estratégia insistir (alto ticket, opt-in, histórico), só pergunta, sem oferta, sem botão: "Oi, {{1}}! {Atendente}, da {Loja}. / Ficou alguma dúvida sobre a linha {Nome}? Tamanho, tecido, prazo? / Me responde por aqui que eu ajudo."

### 5.2 SMS (ASCII, sem variável salvo indicação)

| Objetivo | Posição | Texto | Caract. |
|---|---|---|---|
| Carrinho | 3º toque (72 h), só para quem não tem email, carrinho ainda aberto; URL fixa do carrinho | {Loja}: {{1}}, seu carrinho fecha hoje. Frete gratis acima de R$199 ate 23h59: https://{site}/carrinho Sair: responda SAIR | 136 (129 sem nome) |
| Boas-vindas | só com opt-in de SMS e cupom de 1ª compra | {Loja}: bem-vinda! Seu cupom BEMVINDA10 vale 10% na 1a compra ate 20/10: https://{site} Sair: responda SAIR | 121 |
| Promoção | dia final, para quem recebeu o email e não comprou | {Loja}: ultimas horas. 15% off com o cupom PROMO15 so ate hoje 23h59: https://{site}/{campanha} Sair: responda SAIR | 124 |
| Lançamento | Campeões e Fiéis com opt-in, dia do acesso antecipado | {Loja}: chegou a linha {Nome}. Veja antes de todo mundo, ate domingo: https://{site}/{colecao} Sair: responda SAIR | 123 |
| Recompra | fim do ciclo, Fiéis, frete como oferta | {Loja}: hora de repor seu {produto}? Frete gratis acima de R$149 ate 25/10: https://{site}/{categoria} Sair: responda SAIR | 125 |
| Reativação | última chamada para Em risco, depois do email | {Loja}: faz tempo! Volte com 20% off usando VOLTEI20 ate 25/10: https://{site} Sair: responda SAIR | 112 |
| Enviado (transacional, sem SAIR) | se a plataforma não envia | {Loja}: seu pedido saiu para entrega. Acompanhe em Minha conta: https://{site}/conta Duvidas: (11) 4000-0000 | 122 |
| Pagamento pendente | transacional | {Loja}: seu pedido esta reservado ate amanha 23h59. Pague em Minha conta: https://{site}/conta | 108 |
| Navegação | não recomendado; só alto ticket com opt-in | {Loja}: o que voce viu continua por aqui, com frete gratis acima de R$199: https://{site}/{colecao} Sair: responda SAIR | 129 |

Gênero de "bem-vinda" pela voz, ou neutro ("boas-vindas!"). Links de rastreio costumam ter 40 a 60 caracteres: reconte com um real.

### 5.3 Push (sem variável; URL com UTM)

| Objetivo | Posição | Título | Corpo |
|---|---|---|---|
| Carrinho | 1 a 2 h após o abandono, sem oferta | Seu carrinho ainda está aqui (28) | Separamos tudo. Frete grátis acima de R$ 199, só até hoje 23h59. (64; sem prazo real, termine em "R$ 199.") |
| Boas-vindas | tarde do dia do email | Bem-vinda à {Loja} (22) | Seu cupom BEMVINDA10 dá 10% na primeira compra até 20 out. (58) |
| Promoção | reforço da abertura (D0, tarde) | 15% off até domingo (19) | Use o cupom PROMO15 em toda a loja. Vale até 19 out, 23h59. (59) |
| Última chamada | último dia, 18h | Últimas horas: 15% off (22) | O cupom PROMO15 vence hoje às 23h59. Frete grátis acima de R$ 199. (66) |
| Lançamento | mesmo dia; Campeões 1 h antes do email | Chegou a linha {Nome} (20) | Nova coleção no ar. Veja antes de todo mundo. (45) |
| Recompra | reforço do email de reposição | Hora de repor o seu {produto}? (25) | Frete grátis acima de R$ 149 até 25 out para quem já é cliente. (63) |
| Reativação | reforço do winback (alcance pequeno) | Faz tempo, né? (14) | Muita coisa mudou por aqui. 20% off com VOLTEI20 até 25 out. (60) |
| Pós-compra | se a plataforma não notifica | Seu pedido saiu para entrega (28) | Acompanhe o rastreio em Minha conta. Dúvidas? Fale com a gente. (63) |
| Avaliação | entrega + 7 | Como está sendo usar? (21) | Sua avaliação ajuda a próxima pessoa a escolher. Leva 1 minuto. (63) |
| Navegação | visitante anônimo: 2 a 4 h depois; identificado: E2 em D+2; 1 por semana; o canal mais adequado | Ainda pensando nisso? (21) | O que você viu continua por aqui. Dá uma segunda olhada. (56) |

### 5.4 Ângulo por segmento

| Segmento | WhatsApp | SMS | Push |
|---|---|---|---|
| Campeão | "você vê antes de todo mundo"; acesso antecipado, brinde, nunca cupom | lançamento, transacional | lançamento 1 h antes do email |
| Fiel | "chegou o complemento do que você já tem"; frete, reposição | recompra com frete, última chamada em data forte; 1 por mês | recompra, promoção em data forte |
| Novo | "para a segunda compra"; cupom moderado com prazo dentro de 1,5 × o ciclo de recompra | última chamada do incentivo de 2ª compra | pós-compra útil, reforço da 2ª compra |
| Em risco (alto valor) | "faz um tempo, né?" com o que mudou; benefício médio, 7 dias | última chamada da reativação, 1 toque | reforço da reativação |
| Hibernando | não usar | nenhum | reforço da oferta única, uma vez |
| Lead | só com opt-in de WhatsApp; promessa da marca | boas-vindas só com opt-in de SMS | boas-vindas, navegação |

Tetos de oferta por segmento em `references/calendario-e-ofertas.md`.

## 6. Armadilhas verificadas

- Sem `update_*`/`delete_*` de template nos três canais; WhatsApp rejeitado vira outro `name`.
- Request de WhatsApp `completed` não é aprovação; só `templateStatus: approved` envia.
- Sem upload de mídia, ícone ou badge pelo MCP: tudo precisa de URL pública ou `file_id` já na plataforma.
- `fallback` de variável não existe na entrada dos três canais.
- `footer` de opt-out do WhatsApp não é campo de entrada; o backend acrescenta.
- UTM: o backend acrescenta nos botões estáticos de WhatsApp (não escreva); não acrescenta em push (escreva); em SMS só se couber.
- SMS: sem encurtador, sem rastreio de clique, sem gestão de SAIR, sem dado de consentimento em `customers`, encoding não informado.
- Push: `badge` aceito na criação mas ausente na leitura; `imageUrl` só pela interface; `cartLink` na `url` não verificado.
- `list_*_templates` dos três canais não pagina; projete sempre.
- Templates padrão da plataforma e testes (placeholders nomeados, "Visitantes Anônimos", `seulinkaqui.com.br`, `link_carrinho` literal) não são modelo: não reaproveite.
