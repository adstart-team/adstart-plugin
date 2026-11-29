---
name: adstart-onsite
description: 'Cria, revisa, atualiza, publica e pausa os ativos onsite de uma loja na Adstart pelo MCP (popups e barras de captura de lead com cupom, aviso de oferta, recuperação de carrinho por intenção de saída, aviso de frete) a partir do message brief da campanha, montando o draftConfig com os elementos do catálogo, o gatilho (tempo, saída, imediato), a frequência, as páginas e a agenda, e respeitando as regras de UX de e-commerce (um popup por página, nunca cobrir o checkout nem o CTA no celular, consentimento LGPD no formulário, o mesmo cupom do brief). Use sempre que o usuário pedir popup, pop-up, modal, barra, captura de email/WhatsApp no site, cupom de primeira compra no site, exit intent, "recuperar quem está saindo", aviso de frete grátis, roleta de cupom, ou pedir para publicar/pausar/corrigir um popup existente, mesmo que não diga "onsite" nem "MCP". Produz só o ativo onsite; a campanha multicanal é da skill adstart-journey-builder. Cria tudo como rascunho e só publica com pedido explícito.'
---

# Ativos onsite na Adstart (adstart-onsite)

Um popup é a única peça de CRM que o cliente vê **antes** de ser cliente: ele captura o lead que as jornadas de boas-vindas vão trabalhar, avisa a oferta da campanha a quem já está na loja e segura quem ia abandonar o carrinho. Também é a peça mais fácil de fazer mal: cobre o produto, aparece no checkout, pede email sem dizer por quê, mostra um cupom diferente do email. Esta skill existe para que cada popup nasça do mesmo **message brief** da campanha (`../../shared/message-brief.md`), use o contrato real do catálogo e siga as regras de UX que separam um popup que converte de um que derruba a conversão da loja.

Camada 3 do plugin `adstart-crm`: **produz** ativos na Adstart, sempre como **rascunho** e só quando o usuário pede. Publicar (`publish_onsite_popup`) e pausar exigem pedido explícito ("publica", "coloca no ar", "ativa", "pausa"). Nunca crie campanha nem nó aqui; devolva o id do popup para o `adstart-journey-builder` ou para o usuário.

## Antes de começar

Leia uma vez por sessão: `../../shared/message-brief.md` (o brief é a entrada), `../../shared/copywriting.md` (método de copy comum e a seção "Popup e barra": título com número em até 7 palavras, linha de apoio, CTA em verbo + ganho, recusa sem culpa, consentimento em uma frase; a seção 10 é a conferência com as outras peças), `voz-<slug>.md` na pasta de trabalho quando existir (a voz da loja, formato em `../../shared/brand-voice.md`; sem ele, a seção "Voz" do kit de marca), `../../shared/mcp-fontes.md` (Code Mode, datas UTC com `Z`, projeção do `return`) e, se o brief citar um segmento, `../../shared/rfm-e-segmentos.md`. Na hora de montar o `draftConfig`, abra `references/catalogo-onsite.md` (contrato verificado, código de cada chamada) e `references/ux-e-modelos.md` (regras de UX e os quatro modelos prontos).

## Fluxo

### 1. Business, brief e inventário

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Guarde `businessId`, `name`, `websiteUrl` e `slug`.
2. Localize o brief (`brief-<slug>-<campanha>.md`). Dele saem objetivo, oferta (cupom, validade, regras), prazo, segmento e CTA. Sem brief, extraia do pedido e pergunte só o que bloqueia: **código do cupom** (nunca invente; o catálogo repete isso em cada recipe), URL de destino, prazo, cor e logo da loja (kit `adstart-brand-kit-<slug>.md` se existir, senão o site).
3. `list_onsite_popups` projetado (nome, status, `kind`, gatilho, `locationMode`, agenda, versão publicada). Dois motivos: evitar duplicata quando o pedido é "corrige", "ativa" ou "muda o cupom" de algo que já existe (aí é `update_onsite_popup`, não `create`), e saber o que já está **publicado** nas mesmas páginas, porque o visitante só deve ver um popup por página.
4. Na primeira vez na sessão, `get_onsite_popup_creation_catalog` sem `elementType` (resumo + recipes) e depois com `elementType` e `detailLevel: "full"` só para os elementos que vai usar. Se o catálogo mostrar campo, estilo ou valor que `references/catalogo-onsite.md` não tem, o catálogo manda.

### 2. Escolher o tipo

Decida pelo objetivo do brief, não pelo que o usuário chamou a peça:

| Objetivo do brief | Recipe do catálogo | Gatilho recomendado | Elementos | Modelo em `ux-e-modelos.md` |
|---|---|---|---|---|
| Captar lead (email/WhatsApp) com cupom de 1ª compra | `lead_capture` + `coupon_offer` | `delay` 5 a 8 s, 1 vez por 24 a 168 h | text, email, (phone), checkbox, button; step `success` com `couponText` | A |
| Avisar oferta ou data (barra/aviso) | `coupon_offer` sem captura | `immediately`, 1 vez por 24 h | text, couponText ou link, button | B |
| Segurar quem vai abandonar (carrinho/exit) | `exit_intent` | `exit`, 1 vez por 12 h | text, (couponText), button, link | C |
| Avisar frete (grátis acima de X, prazo) | aviso sem captura | `immediately` ou `delay` 3 s | text, link | D |
| Captar lead **com um campo da vertical** (porte do pet, tamanho, tipo de pele, esporte) | `lead_capture` + 1 elemento de escolha (ou link para o formulário da CDP) | `delay` 5 a 8 s | text, email, 1 campo da vertical (de `cdp-<slug>.md` ou `shared/cdp-por-vertical.md`, campo ★), checkbox, button | A, com o campo extra; se o catálogo não tiver elemento de escolha, o `success` leva ao formulário de 1 pergunta |
| Gamificar captura | `spin_to_win` | `delay` 3 s | text, spinToWin, email | só com cupons reais do usuário |
| Botão de WhatsApp flutuante | `kind: "whatsappButton"` | sem trigger | text, name, phone, button | existe na conta; reaproveite |

Um popup de captura mostra o cupom **só depois** do envio (no step `success`); mostrar o código no step do formulário entrega o desconto sem o lead.

### 3. Montar o popup

Preencha, nesta ordem, os campos de `create_onsite_popup` (todos verificados em `references/catalogo-onsite.md`):

- `name`: `<Loja> | <Objetivo> | <Campanha ou data>` (ex.: `Onda Marinha | Captura cupom 10% | Black Friday 2026`).
- `deviceTarget`: `both` por padrão; `mobile`/`desktop` quando o layout não cabe nos dois (um popup de 480 px com 6 campos não cabe em celular: faça dois popups ou corte campos).
- `positionDesktop` (`center`, `topLeft`, `topRight`, `bottomLeft`, `bottomRight`) e `positionMobile` (`center`, `top`, `bottom`): captura e exit no centro; aviso de oferta/frete em `bottomRight`/`bottom` ou `top`, para não cobrir o produto. No celular, `bottom` cobre o botão "comprar" fixo de muitas lojas: use `top` para avisos.
- `triggerConfig`: `{ type, value?, frequencyCap: { maxViews, windowHours } }`. Sempre com `frequencyCap`: sem ele, o visitante vê o popup em toda página e fecha a aba.
- `locationMode`: `all` só para captura genérica; `specific` com `pages` para carrinho/checkout/coleção; `pattern` com `urlPatterns` para famílias de URL (ex.: produtos de uma categoria). Nunca inclua checkout ou páginas de pagamento.
- `scheduleStartAt`/`scheduleEndAt`: ISO UTC com `Z`, iguais ao prazo do brief (`2026-11-20T03:00:00.000Z` é 00:00 de 20/11 em Brasília). Oferta com validade sem agenda fica no ar depois de vencida: o cliente copia um cupom morto e abre ticket.
- `draftConfig`: `{ steps: [form, success?], style }`. Monte a partir do modelo mais próximo, com os `id`s únicos, `content` do `text` em HTML simples, um único `button` por step, `checkbox` de consentimento quando houver email/telefone, `link` para a política de privacidade. Cores e fonte do kit de marca.

### 4. Pré-voo (antes de criar)

Confira à mão, porque não há validador local:

- Cupom, valor, validade, mínimo e exclusões **iguais ao brief** e iguais ao que o email/WhatsApp da mesma campanha prometem. Divergência entre canais é a reclamação nº 1 do atendimento.
- Formulário com email ou telefone tem `checkbox` de consentimento com texto claro do uso ("ofertas por email; cancele quando quiser") e `link` da política de privacidade. Sem isso o lead não pode receber campanha (LGPD), e o `adstart-audience-builder` não consegue separar quem consentiu.
- Nenhuma página de checkout, pagamento ou confirmação de pedido em `pages`/`urlPatterns`; `locationMode: "all"` só se nenhum outro popup publicado também for `all` (ver inventário do passo 1).
- Mobile: no máximo 3 campos, botão `buttonFullWidth`, texto de título até 2 linhas, nada em `bottom` cobrindo CTA de compra.
- Texto: promessa em uma linha, motivo em uma linha, CTA em verbo ("Quero meu cupom"), sem "lead", "oportunidade", "ticket" nem as outras palavras de `../../shared/copywriting.md`, seção 8. Voz da loja, não da Adstart: tratamento, emoji, exclamação e vocabulário de `voz-<slug>.md`; o nome da loja em caption no topo, como o guia prevê para popup.
- Mesma promessa, cupom, prazo e tratamento do email e do WhatsApp da campanha (`copywriting.md`, seção 10).
- `frequencyCap` definido; exit intent com `windowHours` ≥ 12; captura com ≥ 24 (168 quando a loja tem tráfego recorrente).

### 5. Criar, validar, entregar

1. `create_onsite_popup` sem `businessId` no input (o contexto injeta; enviar dá erro). Guarde `popup.id` e `popup.status` (`draft`).
2. **Sempre** `get_onsite_popup` em seguida e compare `draftConfig`, `triggerConfig`, `locationMode`, agenda com o que enviou: o backend sanitiza HTML e remove URLs não https, então um `link` ou `image` pode voltar diferente. Reporte qualquer diferença.
3. Para corrigir, `update_onsite_popup` com o mesmo `id` (e `get_onsite_popup` depois). Nunca crie um segundo popup igual.
4. Publicar só com pedido explícito: `publish_onsite_popup` → `get_onsite_popup` e confirme `status: "published"`, `publishedVersion` incrementada e `publishedAt`. Pausar: `pause_onsite_popup` → `get_onsite_popup` com `status: "paused"`. Lembre o usuário que `update` em popup publicado muda o `draftConfig`, não o `publishedConfig`: é preciso publicar de novo.
5. Relate: id, nome, status, tipo, gatilho e frequência, páginas, agenda, lista dos elementos em uma linha cada, o cupom usado e o que ficou pendente (publicação, logo, URL). Escreva o id na linha "onsite" da tabela de mix do brief.

## Limitações verificadas (backend, 16 out 2026, em conta de teste)

- O catálogo documenta `triggerConfig` só nos recipes: `immediately`, `delay` (+ `value` em segundos) e `exit` com `frequencyCap`. `scroll` e `inactivity` aparecem na descrição de `create_onsite_popup`, mas sem o formato do `value`; o formato de `pages` e `urlPatterns` também não está documentado nem há popup na conta usando `specific`/`pattern`. Ao usar qualquer um deles, confira o resultado em `get_onsite_popup` e registre no relatório o que o backend aceitou.
- `style` do popup (raiz) não está no catálogo; os valores em `references/catalogo-onsite.md` vieram de popups reais da conta (`width`, `overlayColor`, `layoutVariant`, `heroImageUrl`, `closeButton*`).
- Não há capability para apagar popup nem para métricas por popup; medir exige `navigation_event_metrics` com `eventTypes` `popup_viewed`, `popup_clicked`, `popup_submitted` (sem quebra por popup confirmada).
- `list_onsite_popups` devolve `draftConfig` e `publishedConfig` inteiros: projete, ou 8 popups já passam de 30 KB.

## Referências

- `references/catalogo-onsite.md`: contrato verificado de cada elemento, `style` raiz, posições, gatilhos, agenda, e o código de cada chamada (catálogo, listar, criar, consultar, atualizar, publicar, pausar) com `return` projetado.
- `references/ux-e-modelos.md`: regras de UX de e-commerce para onsite e os quatro `draftConfig` modelo (captura com cupom, aviso de oferta, exit intent de carrinho, aviso de frete).
- `evals/evals.json`: prompts de teste.
