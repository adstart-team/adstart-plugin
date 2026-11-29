# Cadeias por modo e por tipo de pedido

Uma cadeia é a sequência de skills que o orquestrador roda para um pedido, com o que cada uma recebe, o que devolve e em qual portão para. As cadeias existem para que o usuário não precise saber a ordem; o orquestrador sabe. Em todas valem as mesmas regras: ler o `SKILL.md` da skill ao delegar (`../<skill>/SKILL.md`), passar o que ela espera, registrar no estado depois, e nunca rodar a camada produzir antes do portão 2 nem ativar antes do 4.

## Sumário

1. Mapa das skills (entrada, saída, camada)
2. Reaproveitamento: quando um arquivo existente dispensa a skill
3. Modo `setup`
4. Modo `campanha`
5. Modo `always-on`
6. Modo `review`
7. Modo `peça`
8. Tradução de pedidos para modos (tabela)
9. Quando um insumo opcional falta
10. Modo `importar` (quem já roda CRM)
9. Quando um insumo opcional falta

## 1. Mapa das skills

| Skill | Camada | Entrada | Saída (arquivo ou ids) | Executa actions? |
|---|---|---|---|---|
| `adstart-crm-import` | entender | material do usuário (estratégia, segmentos, calendário, réguas, resultados, marca, descontos; qualquer formato) ou as 10 perguntas do dossiê declarado | `importacao-<slug>.md`; `dossie-<slug>.md` (declarado); `estrategia-`, `calendario-` + briefs, `ofertas-`, `voz-<slug>.md` conforme o material; tabela "Segmentos do usuário" e `adstart-crm-workspace/<slug>/segment-rules.json` | não |
| `adstart-cdp-model` | decidir | dossiê (vertical, seção 13) + `shared/cdp-por-vertical.md` + inventário da CDP | `cdp-<slug>.md` (entidades, campos, relacionamentos, formulários, campo → uso, plano de coleta, privacidade; especificação para criar na interface) | não (registros só por importação a pedido) |
| `adstart-business-360` | entender | businessId | `dossie-<slug>.md`, `adstart-crm-workspace/<slug>/analysis.json`, `rfm_per_customer.json` | não |
| `adstart-audience-explorer` | entender | dossiê | `audiencias-<slug>.md` (candidatas com total real e filtros JSON) | não |
| `adstart-catalog-intel` | entender | dossiê + feed + estoque + margem (usuário) | `catalogo-<slug>.md` (veredito do feed, heróis por objetivo e segmento) | não |
| `adstart-voice-of-customer` | entender | bases de conhecimento + fontes do usuário | `voz-do-cliente-<slug>.md` e seção 10 do dossiê atualizada | não |
| `adstart-brand-voice` | entender | o que o usuário disse + site (WebFetch) + templates publicados e aprovados (`list_email_templates`, `list_whatsapp_templates`) + voz do cliente e avaliações + kit de marca se existir | `voz-<slug>.md` (guia de voz: traços, eixos, vocabulário, frases, regras de forma, assinatura e voz por canal) | não |
| `adstart-crm-strategy` | decidir | dossiê | `estrategia-<slug>.md` (objetivos, ordem de ativação, mix de canal, frequência, aprovações pendentes) | não (só preview) |
| `adstart-campaign-calendar` | decidir | dossiê (+ estratégia, + ofertas) | `calendario-<slug>.md` + um `brief-<slug>-<campanha>.md` por campanha | não (só preview) |
| `adstart-offer-policy` | decidir | dossiê (+ estratégia) + margem e cupons (usuário) | `ofertas-<slug>.md` (tetos, mecânicas, modelo da seção "Oferta") | não |
| `adstart-audience-builder` | produzir | brief ou calendário (+ `audiencias-<slug>.md`) | audiências criadas (ids) escritas no brief | `create_audience` |
| `adstart-email-template` | produzir | brief + kit de marca | `adstart-brand-kit-<slug>.md`; templates de email (ids, draft) | `create_email_template_from_builder_document` |
| `adstart-whatsapp-template` | produzir | brief + kit | templates WhatsApp (ids, `templateStatus`) | `create_whatsapp_template_request` |
| `adstart-sms-template` | produzir | brief + kit | templates SMS (ids) | `create_sms_template` |
| `adstart-push-template` | produzir | brief + kit | templates push (ids) | `create_push_template` |
| `adstart-onsite` | produzir | brief + kit | popups (ids, draft) | `create_onsite_popup`, `publish_*` a pedido |
| `adstart-journey-builder` | produzir | brief com ids de peças e audiência | campanhas em rascunho (id, grafo), checklist pré-ativação | `create_message_campaign_draft`, nós; ativa só a pedido |
| `adstart-campaign-review` | aprender | campanhas ativas, briefs, estratégia | `review-<slug>-<periodo>.md` | não |
| `adstart-knowledge-base-curator` | aprender | voz do cliente, review, promoções ativas, bases propostas pelo cx-review | bases de conhecimento (ids) | `create_/update_knowledge_base` a pedido |
| `adstart-cx-review` | aprender | bases, sugestões, campanhas e popups (MCP) + exportação do helpdesk ou WhatsApp (usuário, opcional) | `atendimento-<slug>-<periodo>.md`, `bases-propostas-<slug>-<periodo>.md`, `adstart-crm-workspace/<slug>/cx/<periodo>/` | não |

O brief (`../../shared/message-brief.md`) é o fio: calendário e estratégia escrevem objetivo, segmento, mix de canal e oferta; o builder escreve o id da audiência; cada skill de peça escreve o id da peça na tabela de mix; o journey-builder lê a tabela e escreve o id da campanha e o grafo. Para jornadas always-on (que o calendário não cobre), o orquestrador escreve o brief a partir da ficha da jornada na estratégia (seção 4) e da política de oferta, no mesmo template, com nome `brief-<slug>-<jornada>.md` (ex.: `brief-casa-verde-carrinho.md`).

## 2. Reaproveitamento

| Arquivo na pasta | Reaproveita quando | Refaz quando |
|---|---|---|
| `dossie-<slug>.md` | até 30 dias da data de referência | > 30 dias; usuário pede; a loja mudou de plataforma ou integrou pedidos novos |
| `audiencias-<slug>.md` | mesmo dossiê e até 30 dias | dossiê novo (C pode mudar) |
| `catalogo-<slug>.md` | até 14 dias (estoque e preço mudam rápido) | campanha ★★★ a menos de 7 dias (conferir heróis); feed corrigido |
| `voz-do-cliente-<slug>.md` | até 90 dias | usuário trouxe avaliações ou exportação nova |
| `voz-<slug>.md` | sempre (até a marca mudar) | usuário diz que a marca ou o site mudou; peças aprovadas no portão 3 contrariaram o guia e o usuário preferiu as peças |
| `estrategia-<slug>.md` | dentro do período que declara | período acabou; review mudou metas; dossiê novo com segmentos muito diferentes |
| `ofertas-<slug>.md` | enquanto a margem não mudar | margem informada depois de uma versão "tetos padrão"; cupons novos |
| `calendario-<slug>.md` | dentro do período | período acabou; pedido de data fora dele (aí só a ficha nova, não o calendário inteiro) |
| `brief-<slug>-<campanha>.md` | até a data da campanha | campanha passou (vira referência para a edição seguinte, não se reusa) |
| `adstart-brand-kit-<slug>.md` | sempre | usuário diz que a marca mudou |
| `review-<slug>-<periodo>.md` | referência | nunca se refaz; cada período tem o seu |
| `importacao-<slug>.md` e todo arquivo com `origem: importado` ou `declarado` | sempre, até o usuário dizer que a loja ou a estratégia mudou | só a pedido; nunca por idade. Depois do primeiro review, ofereça (não imponha) o dossiê calculado para conferir C, % de recompra e segmentos |

Diga ao usuário, no início, o que será reaproveitado e com que data. Ele pode mandar refazer; você não refaz por conta própria.

## 3. Modo `setup` (do zero)

Pedidos: "monta meu CRM", "do zero", "por onde começo", "quero o CRM completo", "me ajuda a vender mais pelo email" sem nada na pasta.

| # | Skill | Obrigatório | Entrada | Saída | Portão depois |
|---|---|---|---|---|---|
| 1 | `adstart-business-360` | sim | businessId, período (24 meses) | `dossie-<slug>.md`, workspace | — |
| 2 | `adstart-audience-explorer` | sim (é barato e evita prometer 1.610 e entregar 400) | dossiê | `audiencias-<slug>.md` | — |
| 3 | `adstart-catalog-intel` | recomendado; obrigatório se alguma peça mostrará produtos | dossiê, margem se houver | `catalogo-<slug>.md` | — |
| 4 | `adstart-voice-of-customer` | recomendado; obrigatório se o dossiê seção 10 estiver vazio | bases, fontes do usuário | `voz-do-cliente-<slug>.md` | **1 Diagnóstico** |
| 5 | `adstart-crm-strategy` | sim | dossiê, oportunidades aprovadas, período | `estrategia-<slug>.md` | — |
| 5b | `adstart-cdp-model` | se a seção 13 do dossiê aponta lacuna ★ para a vertical e a estratégia escolheu dados a coletar | dossiê, estratégia 8b, inventário | `cdp-<slug>.md`; pendência "criar na interface" | — |
| 6 | `adstart-offer-policy` | sim | dossiê, estratégia, margem e cupons (perguntados no portão 2; na primeira passagem roda com tetos padrão) | `ofertas-<slug>.md` | — |
| 7 | `adstart-campaign-calendar` | sim (trimestre seguinte) | dossiê, estratégia, ofertas | `calendario-<slug>.md`, briefs de campanha | — |
| 7b | orquestrador (`plano-<slug>.json` + `scripts/render_plano.py`) | sim | estratégia, calendário, ofertas, audiências, briefs, kit de marca | `plano-<slug>.html` na marca da loja: barra lateral com portões, diagramas de fluxo, agenda semana a semana com cada envio como ficha + prévia, confirmações | **2 Plano** |
| 8 | orquestrador | sim | estratégia seção 4, ofertas | briefs das jornadas always-on aprovadas (`brief-<slug>-<jornada>.md`) | — |
| 9 | `adstart-audience-builder` | sim | briefs, `audiencias-<slug>.md` | ids no brief | — |
| 9b | `adstart-brand-voice` | sim, se `voz-<slug>.md` não existe (só leitura; 10 a 15 min) | usuário, site, templates publicados e aprovados, `voz-do-cliente-<slug>.md`, kit de marca se já houver | `voz-<slug>.md` | — |
| 10 | `adstart-email-template` | sim (email é o canal base) | brief, `voz-<slug>.md`, kit | kit de marca; emails (ids) | — |
| 11 | `adstart-whatsapp-template`, `adstart-sms-template`, `adstart-push-template` | conforme o mix de canal do brief e o consentimento aprovado | brief, kit | ids e status | — |
| 12 | `adstart-onsite` | se a estratégia pede captura ou a campanha tem aviso onsite | brief, kit | popups (ids) | **3 Peças** |
| 13 | `adstart-journey-builder` | sim | briefs com ids | campanhas em rascunho, checklist | **4 Ativação** |
| 14 | `adstart-knowledge-base-curator` | sim se alguma campanha tem cupom | briefs, voz do cliente | base de promoção (id) | — (antes ou logo depois da ativação) |

Ordem dentro da produção: audiências antes das peças (o brief precisa do tamanho real para o copy de prova social e o journey-builder exige o id), guia de voz antes de qualquer peça (`adstart-brand-voice` é da camada entender e só lê; entra aqui, e não antes do portão 1, porque é onde o kit de marca de rodadas anteriores já existe para ser lido e onde a voz passa a ser usada; se cada skill de peça inferir o tom sozinha, as peças saem com cinco vozes), email antes dos outros canais (o email escreve o kit de marca visual e a "Mensagem central" do brief, que WhatsApp, SMS e push reaproveitam), popups por último (dependem do cupom já no email), e só então o grafo. O portão 3 fecha com a conferência de voz entre as peças de cada campanha (`portoes.md`).

Limite de produção no primeiro ciclo: as jornadas do primeiro mês da ordem de ativação (máximo 3) mais as campanhas do calendário com data a menos de 45 dias. O resto fica no calendário como "próximas rodadas"; produzir 10 jornadas de uma vez é o jeito mais rápido de ativar nenhuma.

Tempo estimado (sessões de trabalho, não de relógio): dossiê 20 a 60 min (exportações grandes levam minutos; conta pequena, menos); explorer, catálogo e voz 10 a 15 min cada; estratégia, política e calendário 15 a 30 min cada; portão 2 depende do usuário; audiências 10 min; cada email 15 a 25 min; WhatsApp 10 min + aprovação da Meta (minutos a dias); popup 10 min; cada campanha no journey-builder 10 a 15 min. Um `setup` completo com 3 jornadas e 1 campanha de calendário ocupa de 2 a 4 sessões, com os portões no meio.

Pendências típicas ao fim: publicar emails na interface; aprovação da Meta; cupons na plataforma de e-commerce; cooldown e `entryMode` na interface; GA4; correção do feed; SDK de carrinho; `categories.csv`.

## 4. Modo `campanha` (uma campanha, de calendário ou pontual)

Pedidos: "faz uma campanha de Dia das Mães", "quero vender mais no Natal", "reativa quem sumiu", "manda uma promoção para quem comprou X", "lançamento da coleção".

| # | Skill | Obrigatório | Observação | Portão depois |
|---|---|---|---|---|
| 0 | `adstart-business-360` | só sem dossiê válido | com dossiê de até 30 dias, pule e diga a data | **1** só se rodou |
| 1 | `adstart-audience-explorer` | se `audiencias-<slug>.md` não existe ou a campanha pede um recorte novo (categoria X, UF) | só os candidatos da campanha, numa chamada | — |
| 2 | `adstart-catalog-intel` | se a peça mostra produtos e o catálogo tem > 14 dias | só os blocos da campanha (heróis da data, cross-sell do produto-âncora) | — |
| 3 | `adstart-campaign-calendar` | sim, só a ficha desta data | com estratégia: segue o mix de canal dela; sem estratégia: canal padrão (email abertura, WhatsApp VIP e última chamada) e diz "a confirmar". Verifica o orçamento de contato contra as jornadas ativas (estado, seção Campanhas) | — |
| 4 | `adstart-offer-policy` | se `ofertas-<slug>.md` não existe ou a campanha pede oferta fora da política | só a seção "Oferta" do brief desta campanha, com a margem do estado | **2 Plano** (ficha + oferta + audiências candidatas) |
| 5 | `adstart-audience-builder` | sim | audiências por fase (aquecimento, acesso antecipado, abertura, última chamada) e supressão | — |
| 5b | `adstart-brand-voice` | se `voz-<slug>.md` não existe | só leitura; lê o kit de marca se já houver | — |
| 6 | skills de peça | conforme o mix: email sempre; WhatsApp/SMS/push/onsite se a ficha pede e o consentimento existe | uma peça por fase do T-menos, todas na voz de `voz-<slug>.md`; conferência de voz no portão | **3 Peças** |
| 7 | `adstart-journey-builder` | sim | grafo 6 da biblioteca (promoção com lembrete e última chamada), `scheduling: once` com `scheduledTime` por fase ou uma campanha por fase | **4 Ativação** |
| 8 | `adstart-knowledge-base-curator` | se há cupom | base da promoção antes do disparo | — |

Reativação ("reativa quem sumiu") é uma campanha pontual para Em risco e Hibernando com grafo 5 (`once` + `includeExistingMembers`), ou uma jornada contínua se a estratégia a listou como always-on; pergunte no portão 2 qual das duas, recomendando a pontual quando a base ainda não tem jornadas e a contínua quando já tem. Antes de reativar em massa, confira a entregabilidade na seção 9 do dossiê: bounce > 2% coloca limpeza e sunset antes.

Tempo: 1 a 2 sessões. Pendências típicas: cupom na plataforma; publicação dos emails; aprovação da Meta para a última chamada por WhatsApp; conferir heróis com estoque em T-7; data do review (D+15 para ★★★, D+10 para ★★, D+7 para ★, conforme o calendário).

Datas ★★★ a menos de 21 dias: diga que o T-menos completo não cabe e proponha a versão reduzida (abertura + última chamada, sem aquecimento nem acesso antecipado); a menos de 7 dias, só um envio e a próxima edição no calendário.

## 5. Modo `always-on` (ligar as jornadas comportamentais)

Pedidos: "liga o básico", "automações", "carrinho abandonado e boas-vindas", "pós-compra", "quero as réguas rodando".

| # | Skill | Obrigatório | Observação | Portão depois |
|---|---|---|---|---|
| 0 | `adstart-business-360` | só sem dossiê válido | | **1** só se rodou |
| 1 | `adstart-crm-strategy` | se `estrategia-<slug>.md` não existe ou expirou | é ela que dá a ordem de ativação e a ficha de cada jornada (seção 4) | — |
| 2 | `adstart-offer-policy` | se `ofertas-<slug>.md` não existe | a seção "Ofertas por jornada" é o que cada brief copia | — |
| 3 | `adstart-audience-explorer` | se `audiencias-<slug>.md` não existe | só as audiências das jornadas do mês (Lead, Novo 2ª compra, Em risco, navegou) | — |
| 4 | orquestrador | sim | **base obrigatória primeiro**: se a Adstart ainda não tem status de pedido (aguardando pagamento, aprovado, despachado, entregue, cancelado) e carrinho abandonado, eles entram nesta rodada antes de qualquer outra jornada (as cinco campanhas de status contam como uma jornada no limite); depois escolhe as demais (máximo 3 no total, na ordem de ativação; pula as "bloqueadas por dado" e diz o que destrava) e escreve um `brief-<slug>-<jornada>.md` por jornada a partir da ficha da estratégia e da política | **2 Plano** (ordem, fichas, ofertas, audiências candidatas) |
| 5 | `adstart-audience-builder` | para jornadas por audiência (status de pedido: uma audiência por status; boas-vindas, pós-compra, 2ª compra, reativação, navegou); carrinho usa `trigger: cart` e não precisa | `newMembersOnly` na campanha; audiência de supressão por opt-in | — |
| 6 | `adstart-catalog-intel` | se as peças mostram produtos (pós-compra cross-sell, 2ª compra, boas-vindas) | blocos de entrada, recompra e cross-sell | — |
| 6b | `adstart-brand-voice` | se `voz-<slug>.md` não existe | só leitura; lê o kit de marca se já houver | — |
| 7 | skills de peça | email sempre; WhatsApp no E2 de carrinho e no resgate de alto valor se aprovado; push como reforço se há app; `adstart-onsite` para a captura que alimenta boas-vindas | 2 a 3 peças por jornada, na voz de `voz-<slug>.md`; conferência de voz no portão | **3 Peças** |
| 8 | `adstart-journey-builder` | sim | grafos 0 a 5 da biblioteca (0 = status de pedido, uma campanha por status); `continuous`; decisão de saída antes de cada toque; `isInBusinessHours` antes de WhatsApp/SMS | **4 Ativação** |
| 9 | `adstart-knowledge-base-curator` | se alguma jornada leva cupom (E3 de carrinho, 2ª compra, boas-vindas) | | — |

Ordem padrão quando a estratégia não existe e o usuário não quer esperar por ela: pós-compra e captura; carrinho (se o SDK captura); 2ª compra; reativação e resgate de alto valor; reposição e VIP; sunset; navegação e boas-vindas completas (ver `../adstart-crm-strategy/references/priorizacao.md`). Diga que é a ordem padrão do plugin e que a estratégia pode mudá-la.

Tempo: 1 a 3 sessões para 3 jornadas. Pendências típicas: SDK de carrinho; publicação dos emails; Meta; cooldown e `entryMode` na interface (sem eles, jornada contínua pode reincluir o cliente); review semanal nas 4 primeiras semanas.

## 6. Modo `review` (ciclo de aprendizado)

Pedidos: "o que está funcionando?", "como foi a Black Friday?", "quanto rendeu o carrinho?", "qual variante ganhou?", "vale continuar?".

| # | Skill | Obrigatório | Observação | Portão depois |
|---|---|---|---|---|
| 1 | `adstart-campaign-review` | sim | período (padrão 30 dias; campanha específica desde `firstSentAt`); metas dos briefs e da estratégia; campanhas do estado | — (apresentar "manter / ajustar / parar" e pedir aprovação dos ajustes) |
| 2 | ajustes, pela skill dona | conforme o review | pausar ou corrigir nó: `adstart-journey-builder`; refazer peça: skill de canal (`update_*` para email; template novo para WhatsApp, SMS, push); limpar audiência: `adstart-audience-builder` (audiência nova; a antiga não se apaga); meta ou ordem de ativação: `adstart-crm-strategy` (edição da seção 8 e 11) | **3** se houve peça nova; **4** se a campanha foi pausada e vai reativar, ou se uma variante vencedora vira campanha nova |
| 3 | `adstart-knowledge-base-curator` | sim se o review apontou dúvida de cupom, link quebrado ou pergunta no WhatsApp; ou se há promoção encerrada com base "vigente" | | — |
| 4 | orquestrador | sim | grava no estado: metas revisadas, variante vencedora, próximo teste, próxima data de review; atualiza "Decisões aprovadas" | — |

Quando o pedido é sobre **atendimento** ("como está o atendimento?", "a IA está respondendo bem?", "o que mais gera contato?", exportação de tickets), a cadeia é `adstart-cx-review` → `adstart-knowledge-base-curator` (itens de `bases-propostas-<slug>-<periodo>.md`, a pedido) → `adstart-journey-builder` (jornada de status de pedido ou de pagamento pendente, a pedido, com portão 4). Sem exportação, o cx-review entrega a prontidão e diz o que a exportação acrescentaria; não force a cadeia inteira.

Alerta de reputação (bounce > 2%, reclamação > 0,1%): não espere o ritual; recomende pausar no mesmo dia e, com o pedido do usuário, delegue ao journey-builder.

Tempo: 1 sessão (exportações + análise 20 a 40 min; ajustes conforme). Pendências típicas: WhatsApp sem métrica por campanha (contagem à parte); pedidos sem email fora da atribuição; benchmark sem email; GA4 para atribuição por UTM.

## 7. Modo `peça` (uma peça só)

Pedidos: "cria um email de carrinho", "escreve um WhatsApp de boas-vindas", "faz um popup de cupom de primeira compra", "um SMS de última chamada", "um push de lembrete".

Delegue direto à skill de canal (`../adstart-email-template/SKILL.md`, `../adstart-whatsapp-template/SKILL.md`, `../adstart-sms-template/SKILL.md`, `../adstart-push-template/SKILL.md`, `../adstart-onsite/SKILL.md`), passando o que a pasta já tem: o brief da campanha se existir (`brief-<slug>-<campanha>.md`), o guia de voz (`voz-<slug>.md`), o kit de marca, o catálogo (heróis) e a voz do cliente (objeções). Sem `voz-<slug>.md`, proponha rodar `adstart-brand-voice` antes (10 a 15 minutos, só leitura); se o usuário tiver pressa, a skill de peça segue com o mínimo da seção "Voz" do kit e a pendência "guia de voz" entra no estado. Sem brief, a skill extrai do pedido e pergunta o que bloqueia; você responde o que o estado já sabe (cupom aprovado, link do carrinho, tom). A skill cria o rascunho e para; não há portão, porque nada vai para o cliente final sem campanha. Registre a peça no estado (seção Peças) e o brief parcial que a skill escreveu, e termine com uma linha: "para colocar numa campanha, peça 'monta a jornada de carrinho' (modo always-on) ou 'campanha de <data>'".

Uma peça fora de contexto merece uma pergunta só, antes de delegar, quando o pedido contradiz a política ou a estratégia (cupom no E1 de carrinho, desconto para Campeão, SMS como primeira peça): aponte a regra, proponha a alternativa e siga com o que o usuário decidir.

## 8. Tradução de pedidos para modos

| Pedido (exemplos) | Modo | Cadeia reduzida? |
|---|---|---|
| "monta meu CRM", "começa do zero", "o que a gente tem e o que fazer" | `setup` | não |
| "me ajuda a vender mais pelo email/WhatsApp" sem arquivos na pasta | `setup` | sim: pare no portão 2 e pergunte se quer produzir já |
| "me ajuda a vender mais" com dossiê e estratégia válidos | `always-on` se a estratégia tem jornadas não ativadas; senão `campanha` da próxima data ★★★ | sim |
| "quero vender mais no Natal / na Black Friday / no Dia das Mães" | `campanha` | só a ficha da data |
| "faz uma campanha de X", "lançamento", "promoção para quem comprou Y" | `campanha` | só a ficha |
| "reativa quem sumiu", "traz de volta os inativos" | `campanha` (pontual) ou `always-on` (reativação contínua): perguntar no portão 2 | sim |
| "liga o básico", "automações", "carrinho e boas-vindas", "pós-compra" | `always-on` | jornadas citadas, ou as 3 primeiras da ordem |
| "o que está funcionando?", "como foi X?", "quanto rendeu?" | `review` | período ou campanha |
| "a IA está negando o cupom", "treina o atendimento" | `review` reduzido: só `adstart-knowledge-base-curator` | sim |
| "como está o atendimento?", "a IA está respondendo bem?", "o que mais gera atendimento?", "analisa esses tickets" | `review` reduzido: `adstart-cx-review` (+ curadoria e journey-builder a pedido) | sim |
| "cria um email / WhatsApp / SMS / push / popup de X" | `peça` | direto |
| "quanto dá pra ganhar com recompra?", "raio-x da loja" | `setup` reduzido: só `adstart-business-360` (+ explorer se perguntar tamanho) e portão 1 | sim |
| "quais datas aproveitar no trimestre?" | `setup` reduzido: dossiê (se não houver) + `adstart-campaign-calendar`; parar no portão 2 | sim |
| "quanto de desconto posso dar?" | só `adstart-offer-policy` (pergunta margem antes) | sim |
| "o que coletar dos clientes?", "como usar a CDP", "quero saber o pet / o filho / o tamanho / a pele do cliente", "monta o formulário de perfil", "que entidade criar" | só `adstart-cdp-model` (lê o dossiê se houver; inventário da CDP; escreve `cdp-<slug>.md`) | sim |
| "quantos clientes em risco tem?" | só `adstart-audience-explorer` (ou business-360 se não houver dossiê) | sim |
| "como a loja fala?", "define o tom de voz", "as peças parecem de IA", "padroniza o texto entre email e WhatsApp" | só `adstart-brand-voice` (lê site, templates e voz do cliente; escreve `voz-<slug>.md`) | sim |
| "já tenho estratégia / segmentação / calendário / régua", "segue a planilha", "estou migrando do Klaviyo / RD / Mailchimp", "aproveita o que já tenho", material de CRM enviado | `importar` → o modo que o pedido implica | sim: nada do que foi importado se refaz |
| "conheço a loja, não preciso de diagnóstico", "não quero esperar o raio-x", "parte direto para a campanha de X" | `importar` reduzido (dossiê declarado em 10 perguntas) → `campanha` ou `always-on` | sim: portão 1 vira uma linha |
| "usa os meus segmentos", "meus nomes são VIP, Recorrentes, Inativos" | `importar` reduzido (tabela "Segmentos do usuário" + `segment-rules.json`) → `adstart-audience-explorer` para dimensionar | sim |

Em dúvida entre dois modos, escolha o mais barato que entrega o que foi pedido e diga a alternativa em uma linha.

## 9. Quando um insumo opcional falta

| Falta | O que fazer | O que declarar |
|---|---|---|
| `estrategia-<slug>.md` (modo campanha) | calendário com canal padrão e segmentos em ordem padrão | "mix de canal e audiências a confirmar na estratégia" no brief e no estado |
| `ofertas-<slug>.md` | tetos de `../../shared/politica-de-oferta.md` | "tetos padrão do plugin" em cada brief; perguntar margem no portão 2 |
| `catalogo-<slug>.md` | peça com `SmartProducts` ou produtos que o usuário indicar; heróis da seção 6 do dossiê sem checagem de estoque | "heróis sem estoque conferido" como pendência |
| `voz-do-cliente-<slug>.md` | seção 10 do dossiê (classificação por palavra-chave) | peças sem prova social que dependa de avaliações; promessas só as da seção 10 |
| `audiencias-<slug>.md` | builder faz o preview na hora | nada a declarar; o preview é obrigatório no builder de qualquer forma |
| Kit de marca | a primeira skill de peça (email) monta pelo site | mostrar as 5 linhas no portão 3 |
| `voz-<slug>.md` | rodar `adstart-brand-voice` antes das peças (padrão); se o usuário recusar por pressa, cada skill de peça usa a seção "Voz" do kit | "voz inferida por cada skill; conferência de voz do portão 3 compara as peças entre si" e pendência "guia de voz" com dono orquestrador |
| Consentimento de WhatsApp/SMS desconhecido | tirar o canal do mix até o usuário confirmar | pendência "confirmar opt-in" com dono |
| Feed inutilizável | peças com `Image` + `Button` e URLs do usuário; sem `Products` | aviso no portão 1 e pendência "corrigir feed" |
| SDK sem carrinho | jornada de carrinho fora desta rodada | pendência "instalar SDK de carrinho"; carrinho entra na próxima rodada |
| Dossiê de prontidão (conta sem pedidos) | tudo vira plano de prontidão: boas-vindas pelo canal que a base tem, captura onsite, integração de pedidos como objetivo | dizer no topo de todo portão |

## 10. Modo `importar` (quem já roda CRM)

**Quando**: o usuário traz material de CRM (estratégia, segmentos, calendário, réguas, briefs, resultados, manual de marca, política de desconto) em qualquer formato, cita a ferramenta anterior, ou diz que conhece a loja e não quer esperar o diagnóstico. Marque o perfil como experiente no estado.

**Cadeia**:

1. `adstart-crm-import` (obrigatório): inventário do material, conversão para os contratos do plugin com marcas de origem, dossiê declarado (as 10 perguntas que o material não respondeu, de uma vez), tabela "Segmentos do usuário" e `segment-rules.json` quando houver segmentação própria, `importacao-<slug>.md` com inferências a confirmar, o que o plugin pula, o que ainda vale calcular e observações do plugin. Se já houver arquivo do plugin que o material também cobre, a skill pergunta substituir / completar / manter; você não decide por ela.
2. Registre no estado: cada arquivo com origem "importado de <fonte>" ou "declarado", as decisões que o material já traz (tetos, "VIP sem cupom", canais com consentimento) em "Decisões aprovadas" com a fonte, o perfil, e as inferências a confirmar como pendências com dono "você, responder aqui".
3. `adstart-audience-explorer` (opcional; recomendado quando há segmentos próprios): mede cada linha da tabela "Segmentos do usuário" na Adstart; a diferença entre o tamanho declarado e o real entra no portão seguinte.
4. **Portão 1 vira uma linha** ("diagnóstico declarado por você em dd/mm; o plugin pula o raio-x; o que ele acrescentaria: afinidades, coortes, sazonalidade por hora, ruptura por SKU") e não para, salvo lacuna que bloqueie o modo seguinte (nenhum canal com consentimento conhecido, nenhuma data, nenhum segmento). As inferências a confirmar vão junto com as perguntas do portão 2.
5. Siga no modo que o pedido implica, com o que foi importado no lugar do que o plugin produziria: `campanha` (a ficha da data vem do calendário importado; `adstart-campaign-calendar` só completa as fases T-menos se faltarem), `always-on` (as fichas de jornada importadas viram os briefs; `adstart-crm-strategy` não roda se a estratégia importada tem a ordem de ativação) ou `review` (a linha de base externa é a comparação). `adstart-brand-voice` roda só se não veio guia de voz; `adstart-offer-policy` só se não veio política ou se a margem for informada depois.

**Não faz**: refazer o dossiê por conta própria, renomear segmentos, "melhorar" a estratégia importada, criar qualquer coisa na Adstart antes do portão 2 do modo seguinte.

**Tempo**: 20 a 40 min para a importação (mais para material grande ou em PDF escaneado) + o tempo do modo seguinte, que costuma cair pela metade porque as perguntas dos portões já têm resposta no material.

**Pendências típicas**: confirmar inferências; status real na Adstart das jornadas que rodavam na outra ferramenta (existem? estão ativas?); tamanho real dos segmentos; cupons citados no material existem na plataforma?; cálculo do dossiê depois do primeiro review (oferecido, não imposto).

