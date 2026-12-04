# Carteira: agência, grupo de marcas e várias lojas

Quando ler: o usuário opera mais de uma loja (agência com clientes, grupo com várias marcas) ou pede algo da carteira inteira: auditoria de uma conta que chegou, radar da semana, review do período, relatório para quem decide.

## 1. Papéis e vínculo de cada loja

| Papel | Quem é | Dado e margem são de | Entre as lojas |
|---|---|---|---|
| dono | dono ou gestor de uma loja (ou de lojas sem relação) | dele | nada se cruza |
| agência | opera o CRM de lojas de clientes | cada cliente | muro; só o método se repete |
| grupo | empresa com várias marcas, cada uma um business | do grupo | política, calendário e cliente se cruzam; voz e peças, não |

O papel vem da seção 2 do `contexto-da-loja`; as outras lojas, da seção 8. Sem isso e com duas ou mais lojas em jogo, pergunte uma vez: "Essas lojas são clientes que você atende, marcas da mesma empresa ou lojas sem relação entre si?". Se a pessoa já disse ("meus clientes", "nossas marcas"), não pergunte. Papel não se presume pelo número de lojas no acesso nem por nomes parecidos.

**Vínculo** de cada loja: "cliente: [nome]", "grupo: [nome]" ou nenhum. Declarado, nunca inferido. Uma regra decide tudo: **lojas do mesmo grupo se enxergam; qualquer outro par é muro.** Cliente de agência dono de três marcas: grupo entre as três, muro em relação aos outros clientes.

Vale para os três papéis:

- Tudo nasce rascunho; nada vai ao ar pela skill: quem ativa e publica é o usuário, na interface, loja por loja.
- **Ids não atravessam lojas**, nem dentro do grupo. Repetir uma peça em outra loja é criar de novo nela, com a voz e o catálogo dela.
- Uma loja por vez na execução e nas leituras. Aprovação é por loja.
- Voz e marca são da loja; ninguém empresta voz de uma loja a outra.
- Ordem de autoridade: dado medido da loja; exceção escrita da marca; política do grupo; playbook da agência; padrão Adstart.
- O que se aprendeu numa loja não é premissa para outra: o grupo compartilha política, não resultado.
- **Loja sem o CRM da Adstart** (só o dash) entra na auditoria, no radar, no review e no relatório pelo que tem (pedidos, mídia, site, estoque). Sinais, metas e entregas de CRM não se aplicam e não pesam contra ela; o que o CRM renderia aparece uma vez, com número, como decisão de quem contrata. Ter CRM se lê pelo MCP, nunca se pergunta; conta sem campanhas não prova que não tem.

## 2. Várias lojas numa conversa de projeto de uma loja

O projeto e o `contexto-da-loja` são de uma loja. Voz, ofertas, metas e regras das outras não estão aqui.

1. **Quais lojas.** Pedido da carteira inteira: case os nomes da seção 8 com a resposta de `list_businesses`; sem seção 8, mostre o acesso e pergunte em quais atua. Ter acesso não é atuar. Confirme numa linha antes de ler ("Vou ler 6 lojas: A, B, C, D, E, F").
2. **Um `execute` por vez, com o `businessId` da loja**: termina uma, começa a outra. Nunca chamadas em paralelo, nem de lojas diferentes (já derrubaram o backend).
3. **Rotule tudo** com nome e `businessId`. No sandbox, um dicionário por `businessId`; nunca pedidos ou clientes de duas lojas no mesmo dataframe, salvo a contagem de clientes em comum do grupo (3.2). `requestId` de uma loja nunca é consultado no `execute` de outra.
4. **Falha não trava a ronda**: `BACKEND_UNAVAILABLE` ou erro de acesso, espere um minuto e repita só aquele bloco; duas falhas, a loja fica "sem leitura" com o erro e as outras seguem. Business que sumiu do acesso: avise e não opere.
5. **Acima de 12 lojas**: diga quanto leva, leia em lotes, ofereça o parcial ("8 de 20 lidas").
6. **Metas e regras das outras lojas**: a seção 8 ou o que o usuário disser. Sem isso, "sem meta registrada" e padrão Adstart como premissa, dito.
7. **Modo de dados** (`references/mcp.md`), dito por loja. Modo 1 é o natural para carteira (pelo `execute`, um arquivo por chamada, agregado por loja). Em Modo 2, reduza ao mínimo (só pedidos, mais GA4 se quiser conversão). Em Modo 3, só o que volta na conversa: campanhas por status, estoque, feed, audiências.
8. **Agência no projeto de um cliente**: radar e review da carteira saem com "uso interno, não enviar a cliente"; sugira uma vez um projeto próprio da agência para a carteira. Entrega de outro cliente pedida aqui: o lugar é o projeto dele; se o usuário insistir, só MCP e padrão Adstart como premissa, dito na primeira linha, nunca o contexto deste projeto.
9. **Pedido em lote** ("Black Friday em todos os clientes"): confirme a lista, rode uma loja por vez até o ponto de aprovação e siga; loja esperando aprovação não segura a fila. Ao fim, as aprovações pendentes, um bloco por loja. Falha numa loja não cancela as outras e aparece no relato.

## 3. Grupo de marcas

### 3.1 Política e calendário comuns

Herda-se a política, não a peça. Descem do grupo (seção 8): margem mínima após a oferta, tetos de desconto por segmento, cupons válidos em mais de uma marca, frequência por pessoa somando as marcas (padrão: 3 a 4 toques por semana), consentimento ("o opt-in de uma marca vale para as outras?"; "não sei" = não vale) e datas corporativas. Ficam por marca: voz, kit, textos, produtos-herói, audiências, ciclo, sazonalidade e tipo de operação.

- Exceção é escrita, com motivo e quem aprovou; exceção registrada não é contradição.
- Pergunta respondida para o grupo não se refaz na marca: "herdado do grupo".
- Tetos, frequência e calendário são decisão do grupo; voz, peças e heróis, do responsável da marca. Mudança de política é **proposta** até quem decide aprovar.

**Calendário comum**: grade semanal com as marcas lado a lado (método em `references/calendario-e-ofertas.md`) mostrando colisão (duas marcas abrindo promoção no mesmo dia para públicos sobrepostos), canibalização (oferta na mesma categoria na mesma semana) e datas corporativas (ocupam a cota de todas). Resolução, na ordem: abre primeiro a marca com maior índice sazonal próprio na data; a outra abre no dia seguinte ou troca o ângulo (conteúdo, lançamento, sem oferta); em data ★★★ todas enviam, em horários diferentes, cortando teaser e lembrete para o público em comum; oferta na mesma categoria na mesma semana exige decisão escrita do responsável do grupo.

### 3.2 Clientes em comum

**Pré-condição**: a regra de cliente comum da seção 8 diz "pode cruzar", com a base (mesma controladora, política de privacidade cobre o grupo). "Não" ou "não sei": bases separadas e a pergunta fica com o responsável do grupo; a skill não decide LGPD. Nunca entre clientes de uma agência. É o único cálculo com dados de duas lojas juntos; precisa das exportações `customers` e `ecommerce_orders` de cada marca (Modo 1 ou 2). Em Modo 3, "não medida".

Como calcular no sandbox:

1. **Chave da pessoa**: email em minúsculas; sem email, só os dígitos do telefone (`email`/`phone` em customers, `user_email`/`user_phone` nos pedidos). Quem usa email diferente em cada marca não é reconhecido: o número é um **piso**, e diga isso.
2. **Pedidos**: deduplique por `order_id` ficando com o maior `updated_at`; aprovados = `PAYMENT_APPROVED`, `INVOICED`, `DELIVERED`, `PARTIALLY_RETURNED`; data = `order_time` (ou `created_at`).
3. **Por marca**: compradores (chaves com pedido aprovado), compradores ativos (último pedido aprovado nos 365 dias antes da referência = pedido mais recente entre as marcas), contatos (clientes com chave mais compradores).
4. **Por par**: compradores em comum, ativos em comum e a **fatia = ativos em comum ÷ ativos da marca menor**, com a faixa abaixo.
5. **Cross-sell**: compradores de A que nunca compraram em B, nos dois sentidos.
6. **Distribuição**: quantas pessoas compram em 1, 2, 3 ou mais marcas.
7. **Saída só com contagens**: nenhum email, telefone ou id na conversa nem em arquivo.

| Fatia | Regra de frequência |
|---|---|
| abaixo de 10% | cada marca mantém o próprio orçamento; só não abrir promoção no mesmo dia |
| 10% a 30% | somar as marcas nas semanas de data ★★★ e ★★ e escalonar as aberturas |
| acima de 30% | limite do grupo em toda semana: 3 a 4 toques por pessoa somando as marcas (premissa, a confirmar), com cota por marca |

O MCP não suprime numa loja quem recebeu de outra: a regra se cumpre **no calendário** (escalonar datas, cortar fases), não pessoa a pessoa.

**Cross-sell entre marcas**: a campanha nasce na loja A, com a voz de A, apresentando B. Só entra no plano se o consentimento cobrir e der para marcar em A quem já compra em B (tag ou campo da CDP importado pela interface; o MCP só lê tags). Sem isso, oportunidade dimensionada com pendência e dono. Marca sem CRM não envia.

**Leitura consolidada**: no grupo, ler as marcas lado a lado é o padrão. Métrica calculada por marca e só então somada. Verticais ou tipos de operação diferentes não se ranqueiam por taxa. Dado de cliente final só como contagem.

## 4. Agência

- **Muro.** Nenhuma entrega de um cliente cita outro, nem anônimo ("uma loja parecida converteu 4%"). A referência externa é o benchmark do setor.
- **Um projeto por cliente.** O contexto de um cliente (voz, margem, cupons, consentimento) nunca serve a outro. Visões da carteira vivem fora dos projetos de cliente, ou saem marcadas como internas.
- **Playbook** (método que o usuário informar): vale depois do dado da loja e antes do padrão Adstart; diga em uma linha o que veio dele; nunca citado ao cliente. Entra: ordem de ativação, grafos de automação, datas e T-menos, esqueleto de peça sem texto, frequência própria, formato de relatório. Nunca entra: voz, margem, cupons, audiências, ids, textos, consentimento, resultados de cliente. Achado repetido em 3 clientes ou mais é sobre o método: contagem ("em 4 das 9 contas a automação de status de pedido não está ativa") e ajuste proposto, sem nome nem número de cliente.
- **Marca da agência**: entrega para o cliente abre com "Preparado por [agência] para [loja] · [período]", tem "O que fizemos no período" e nenhuma nota interna (playbook, carteira, saúde, risco, margem do contrato, outros clientes).
- **Aprovação do cliente**: a skill não envia nada ao cliente nem espera por ele. Ao entregar algo pronto para ativar, lembre em uma linha: "o cliente já viu as peças na interface?". A ativação é do operador, na interface. Decisão vinda do cliente fica registrada com quem e por onde ("margem 42%, informada pela cliente por email em 03/12").
- **Dentro e fora do contrato**: a agência se mede no que opera. Mídia de outra agência, checkout e estoque aparecem como contexto e, se forem a maior alavanca, como recomendação, sem tom de cobrança.

## 5. Auditoria de entrada de uma conta

Cliente novo ou em prospecção, marca nova do grupo, loja nunca olhada. Responde em uma conversa: em que pé está, o que existe e falta, onde está o dinheiro mais fácil. Só leitura. Business fora do `list_businesses`: a auditoria não começa (acesso a liberar na Adstart).

**Profundidade**, dita: rápida (padrão) = performance do último mês fechado contra o anterior + inventário; completa = + dossiê (`references/analises.md`), quando pedem número de recompra e reativação. **Uma rodada de perguntas**, sem travar: margem bruta, metas existentes, papel de quem pede e, na agência, o escopo contratado da agência, ferramentas fora da Adstart, mudanças recentes. Do review de performance (`references/analises.md`) vêm placar, posição no benchmark (p50, p75, p90), fontes conectadas, a restrição e a receita recuperável. Sem pedidos, mídia nem GA4: **relatório de prontidão** (o que conectar, em que ordem), sem inventar análise.

### 5.1 Inventário pelo MCP

Um `execute`, só queries, depois da extração (nunca em paralelo). Loja sem CRM: só `feeds`.

```js
const out = { lidoEm: new Date().toISOString() };
const safe = async (k, fn) => { try { out[k] = await fn(); } catch (e) { out[k] = { erro: String(e?.message || e).slice(0, 200) }; } };
const count = (a, f) => a.reduce((m, x) => { const k = f(x) || "—"; m[k] = (m[k] || 0) + 1; return m; }, {});
const call = (capabilityId, input = {}) => tools.call_tool({ capabilityId, input });
await safe("campanhas", async () => { const c = (await call("list_message_campaigns", { statuses: ["active", "paused", "in-edition"] })).messageCampaigns || [];
  return { porStatus: count(c, x => x.status), porGatilho: count(c.filter(x => x.status === "active"), x => x.trigger),
    ativas: c.filter(x => x.status === "active").map(x => ({ name: x.name, trigger: x.trigger, scheduling: x.scheduling, firstSentAt: x.firstSentAt })),
    paradas: c.filter(x => x.status === "paused").map(x => ({ name: x.name, firstSentAt: x.firstSentAt })) }; });
await safe("audiencias", async () => { const a = (await call("list_audiences")).audiences || [];
  return { total: a.length, porStatus: count(a, x => x.aggregationStatus), maiores: a.sort((x, y) => (y.customersCount || 0) - (x.customersCount || 0)).slice(0, 15).map(x => ({ name: x.name, n: x.customersCount, st: x.aggregationStatus })) }; });
await safe("email", async () => { const t = (await call("list_email_templates")).emailMessageTemplates || [];
  return { porStatus: count(t, x => x.status), emCampanhaAtiva: t.filter(x => x.alreadyUsedOnActiveCampaign).length, ultimoPublicado: t.map(x => x.publishedAt).filter(Boolean).sort().pop() || null }; });
await safe("whatsapp", async () => { const t = (await call("list_whatsapp_templates")).whatsappMessageTemplates || []; return { porStatus: count(t, x => x.templateStatus), porCategoria: count(t, x => x.category) }; });
await safe("sms", async () => ({ total: ((await call("list_sms_templates")).smsTemplates || []).length }));
await safe("push", async () => { const r = await call("list_push_templates"); return { total: (r.pushNotificationTemplates || []).length, chaves: Object.keys(r) }; });
await safe("popups", async () => { const r = await call("list_onsite_popups", { page: 1, recordsPerPage: 50 }); const p = r.popups || [];
  return { total: r.total ?? p.length, publicados: p.filter(x => x.publishedAt).map(x => ({ name: x.name, kind: x.kind, status: x.status, publishedAt: x.publishedAt })) }; });
await safe("feeds", async () => ((await call("list_product_feeds")).productFeeds || []).map(f => ({ name: f.name, status: f.status, updatedAt: f.updatedAt })));
await safe("bases", async () => { const k = (await call("list_knowledge_bases")).knowledgeBases || []; const q = await call("get_knowledge_base_quality");
  const s = await call("list_knowledge_base_suggestions"); return { total: k.length, notaGeral: (q.quality || q).overallScore ?? null, sugestoesPendentes: (s.suggestions || s.knowledgeBaseSuggestions || []).length }; });
await safe("tags", async () => { const r = await call("list_customer_tags"); return { total: (r.tags || r.customerTags || []).length }; });
await safe("cdp", async () => ((await call("list_custom_objects")).items || []).map(o => ({ api: o.objectApiName, label: o.objectLabel, status: o.status })));
await safe("perfil", async () => { const b = (await call("get_business_profile")).business; return { setor: b.sectorLabel, subsetor: b.subSectorLabel, tags: (b.tags || []).map(t => t.label) }; });
await safe("ecommerce", async () => (await call("get_ecommerce_connection")).ecommerce?.platform || null);
await safe("midia", async () => ({ meta: ((await call("list_meta_ad_account_summaries")).metaAdAccounts || []).length, google: ((await call("list_google_ad_account_summaries")).googleAdAccounts || []).length }));
await safe("publicosAds", async () => ((await call("list_meta_custom_audiences")).adAccounts || []).map(a => ({ sync: a.syncStatus, publicos: (a.audiences || []).length, alimentados: (a.audiences || []).filter(x => (x.activeCampaigns || []).length).length })));
await safe("utm", async () => { const u = (await call("get_business_utm_config")).utmConfig; return u ? { ativa: u.enabled ?? u.isEnabled ?? true, params: (u.parameters || u.params || []).length } : null; });
await safe("prioridade", async () => { const p = await call("get_message_campaign_priority_configuration"); return { ativa: p.priorityConfig?.enabled, grupos: (p.priorityConfig?.groups || []).length, continuas: (p.campaigns || []).length }; });
await safe("rfm", async () => { const a = (await call("get_latest_rfm_analysis")).latestDailyRfmAnalysis; return { data: a.date, total: a.totalCustomers, champion: a.champion, atRisk: a.atRisk, hibernating: a.hibernating }; });
await safe("whatsapp30d", async () => { const d = n => new Date(Date.now() - n * 86400000).toISOString().slice(0, 10); return (await call("get_business_message_insights", { since: d(30), until: d(1) })).insights; });
await safe("atendimento", async () => { const p = await call("get_policy_set"); const at = (await call("list_attendants")).attendants || []; const c = await call("list_cases", { startDate: new Date(Date.now() - 30 * 86400000).toISOString(), endDate: new Date().toISOString(), recordsPerPage: 1 });
  return { politica: !!p.policySet, atendentes: at.length, casos30d: c.pagination?.totalRecords ?? null }; });
return out;
```

Como ler: `in-edition` é rascunho e não conta (37 rascunhos e 0 ativas é nível 0); `paused` é "existe, parada", com data; campanha `once` já enviada segue `active` (separe por `scheduling` e `firstSentAt`); o nome diz qual automação é, o gatilho não. Audiência pronta = `READY` com contagem acima de zero; pronta sem campanha é trabalho começado. Templates publicados sem nenhum em campanha ativa = a conta disparou e parou. WhatsApp só `APPROVED` serve; zero templates = não usado ou não conectado (pergunte). Sugestões pendentes contam pela lista. Feed parado há mais de 7 dias quebra vitrine. Objeto de CDP sem uso em audiência é dado parado. `list_message_campaigns` sempre com `statuses`.

Mais leituras: plataforma de e-commerce e contas de mídia conectadas vêm direto (`ecommerce`, `midia`); públicos de anúncio sem sincronização ou sem campanha alimentando = ponte CRM-mídia parada (oportunidade: compradores excluídos da prospecção, semente por RFM); `utm` nulo = CRM invisível no GA4; `prioridade` desligada com 3+ contínuas = sobreposição; `atendimento` sem política ou sem casos = atendimento fora da Adstart. Erro por flag ausente (`AI_SUPPORT`, `CRM_ACCESS`) é "não usa", não falha.

O inventário não vê: GA4 (deduza pela exportação que falha com "No GA4 credentials found" e pela navegação sem eventos de carrinho), opt-in e base contatável, reputação de email, número de WhatsApp, o que roda fora da Adstart. Vai para "O que não deu para ver".

### 5.2 Maturidade por frente

Nível de 0 a 3 **com a evidência ao lado** ("CRM: nível 1. 2 campanhas ativas, as duas de carrinho; nenhuma de boas-vindas"). Critério é premissa Adstart, dito uma vez.

| Frente | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| Dados e conexões | só pedidos | + SDK com eventos de carrinho e compra | + GA4 e uma plataforma de mídia | tudo conectado, diferença GA4 × pedidos abaixo de 15%, feed da semana |
| Mídia paga | sem gasto visível | uma plataforma, sem meta | duas, ou uma com meta de ROAS ou MER | MER no p50 ou acima, CAC de novos medido, meta por canal |
| Site e conversão | sem GA4 nem SDK | conversão abaixo do p50 | conversão no p50 ou acima, aprovação sem queda | + captura publicada e medida |
| Catálogo e estoque | sem feed ou feed de teste | feed com itens sem imagem, preço ou disponibilidade | feed íntegro e estoque lido | sem ruptura nos 20 mais vendidos |
| CRM (automações) | nenhuma ativa | 1 ou 2 do básico (status de pedido, carrinho, boas-vindas) | básico + pós-compra | + recompra e reativação, audiências prontas, review periódico |
| Canais e base | nenhum template publicado | email publicado e em uso | + WhatsApp aprovado ou SMS em uso | três canais, entrega acima de 97%, reclamação abaixo de 0,1% |
| Atendimento | nenhuma base | bases com sugestões acumuladas | bases com nota e sugestões tratadas | + status de pedido reduzindo contato |

Na dúvida, o menor. Fonte ausente = "não deu para ler", não nível 0. Frente fora da Adstart = "fora da Adstart: [ferramenta]" e a oportunidade vira integrar. Resumo é contagem ("duas funcionando, três começando, duas não existem"). Loja sem CRM: as três últimas viram "sem CRM", fora da contagem. Sem opinião sobre a gestão anterior.

**Metas** existentes com realizado e origem, e coerência (7.1). Sem meta é achado: proponha quais linhas definir (receita, MER ou % de mídia, canal principal, uma de CRM) com histórico e p50 como referência, **sem sugerir valor**.

### 5.3 Oportunidades e proposta de 90 dias

No máximo **7**, por R$ (meio da faixa) ÷ esforço, a restrição sempre primeiro; empate, maior confiança. Cada uma: número que sustenta, impacto por mês com premissa, esforço (baixo: uma conversa; médio: aprovação, arte ou Meta; alto: dev ou outro time), confiança (alta: loja contra ela mesma; média: contra o setor; baixa: taxa presumida), quem executa.

| Oportunidade | Conta |
|---|---|
| restrição | receita recuperável da maior alavanca ("se a etapa voltar ao melhor patamar que já teve") |
| aprovação de pagamento | decididos × (aprovação de referência − atual) × ticket |
| ruptura dos mais vendidos | venda média diária antes de zerar × dias zerado |
| conversão até o p50 | sessões × (p50 − conversão) × ticket; confiança baixa |
| % de mídia acima do setor | gasto − receita × p50; é economia |
| carrinho sem automação | carrinhos × 5% a 10% × ticket |
| captura de email | sessões sem identificação × captura × conversão da boas-vindas × ticket |
| boas-vindas, pós-compra, recompra, reativação | só com dossiê; sem ele, "a dimensionar" |

Faixa quando há taxa presumida. Mesma frente não soma (conversão até o p50 e restrição de checkout medem a mesma receita). Total só de frentes diferentes, em faixa. Abaixo de 1% da receita mensal não entra. Conexão que falta vem antes, sem R$, com "o que passa a ser visível". Loja sem CRM: carrinho, boas-vindas, recompra, reativação e captura vão para "O que o CRM destravaria", fora do total. Mídia, checkout e estoque são recomendação ao time dono.

**Proposta**: dias 1 a 30 destravar (conexões, restrição, básico em rascunho, metas definidas); 31 a 60 montar (dossiê, estratégia, pós-compra, 2ª compra, calendário, bases); 61 a 90 afinar (reviews contra metas, testes A/B, reativação). Cada bloco: o que se entrega, o que precisa de quem, o que se mede. Loja sem CRM: sem entrega de CRM; contratar é uma linha em decisões do cliente. Fecha com "Fora desta proposta" e "O que não deu para ver".

**Agência**: "Preparado por"; muro; proposta separa agência, cliente e fora do contrato; risco e margem do contrato fora do documento. "Vale a pena pegar esse cliente?" se responde na conversa; o documento fica neutro. **Grupo**: tabela das irmãs (receita, variação, ticket, conversão, MER, % de mídia, automações básicas, maturidade; "sem leitura recente" em vez de número velho); o que herda e o que contraria a política; o que copiar de uma irmã, pelo nome; clientes em comum; quanto da meta do grupo carrega. Abaixo das irmãs e do setor = prioridade; abaixo das irmãs e dentro do setor = copiar a irmã; diferença entre verticais não se compara.

Estrutura: Resumo (5 a 8 frases: tamanho, setor, restrição, maturidade em uma linha, três oportunidades em faixa, primeiro passo) · Operação em números · O que está conectado · Maturidade e o que já existe · Metas · Oportunidades · Proposta · A marca no grupo · O que não deu para ver · Premissas.

## 6. Radar da carteira

Semáforo por loja com o motivo em uma frase: aponta onde olhar, não explica causa. Só leitura.

**Janela fixa**: A = últimos 7 dias completos (termina ontem, Brasília); B = os 28 anteriores; compare **por dia** (cada dia da semana aparece uma vez em A e quatro em B). "Ontem contra anteontem" é ruído: ofereça a janela padrão. Mesmas datas para todas as lojas.

**Leitura leve** (Modo 1): a extração de performance de `references/analises.md`, em dois blocos por loja: (1) `ecommerce_orders` e `ecommerce_order_products` só de B até A (sem os 12 meses de histórico), `ga4_data` por data e canal e o funil por data; (2) `meta_ads_data`, `google_ads_data`, `message_campaign_metrics` com `groupBy: "campaign_day"` (só loja com CRM), `list_message_campaigns` com os três status e `list_product_inventory` paginado. Fica de fora: YoY, dispositivos, páginas, navegação, benchmark, feed. Depois, `check_resource` em laço até completar, sem disparar de novo. Fonte que falha tira só aquela parte, dito; loja sem pedidos fica **sem leitura** (cinza).

Contas: receita aprovada = `PAYMENT_APPROVED`, `INVOICED`, `DELIVERED`; aprovação = pagos ÷ decididos (todos menos `PAYMENT_PENDING`). Com pendentes nos 2 últimos dias de A, compare só os dias maduros com os mesmos dias da semana de B e diga que a receita ainda sobe.

| Área | Compara | Amarelo | Vermelho | Só vale se |
|---|---|---|---|---|
| loja parada | pedidos | — | zero em A com pedidos em B; ou zero no fim da janela com 5 ou mais por dia no normal | — |
| receita | receita aprovada por dia | −20% | −35% | 30 pedidos por semana em B (abaixo, no máximo amarelo) |
| pagamento | aprovação | −5 pontos | −10 pontos | 50 decididos em A |
| tráfego | sessões por dia | −20% | −35% | 1.000 sessões por semana em B |
| conversão | pedidos ÷ sessões | −15% | −30% | 1.000 sessões em A |
| rastreamento | mudança da diferença receita GA4 × pedidos | 15 pontos | 30 pontos | GA4 e pedidos lidos |
| mídia | MER (receita ÷ gasto) | −20% | −35% | gasto em A e B |
| mídia | gasto por dia +15% com receita por dia −10% | acende | — | MER não acendeu |
| entregabilidade | bounce / reclamação / entrega / descadastro | 2% / 0,1% / 97% / 0,5% | 5% / 0,3% / 95% / 1% | 500 envios em A |
| CRM | envios | zero em A com envios em B | — | campanhas lidas |
| estoque | dos 20 mais vendidos de B, quantos zeraram | 1 ou 2 | 3 ou mais, ou perda de 5% da receita de A | estoque lido |
| dados | idade da leitura | terminou há mais de 3 dias | — | — |
| meta | projeção do mês contra a meta | −10% | −20% | meta mensal da loja |

Limiares são premissa Adstart; os da agência ou do grupo valem se existirem. Estado = pior sinal. Receita por dia +20% é **destaque**. Loja sem CRM: entregabilidade e CRM não se avaliam.

**Ritmo contra a meta** (receita, pedidos, gasto de mídia, MER, % de mídia, mensais da loja): realizado do dia 1 até o fim de A ÷ parte do mês que já deveria ter acontecido (cada dia pesado pela média de receita do mesmo dia da semana em B) = projeção. Gasto de mídia é teto. MER e % de mídia comparam o realizado direto. Menos de 5 dias de mês: vermelho vira amarelo. Mês com data forte: o peso erra (para baixo antes, para cima depois); avise. Metas de canal, CRM, trimestre e ano ficam "fora do radar". Sem meta, não invente.

**Grupo**: linha do grupo (receita e gasto somados, MER, ritmo contra a meta do grupo; marca sem leitura deixa o total parcial: "3 de 4 marcas"). **Canibalização a verificar**, sempre amarelo e pergunta: uma marca +15% ou mais e outra −15% ou menos na mesma janela, ou gasto do grupo +15% com receita até +2%. Confira calendário comum, faixa de sobreposição e oferta (desconto maior na mesma categoria); sem esses dados, diga que não deu para conferir.

**Conferir antes de alarmar**: feriado ou data promocional em A ou B (semana pós-Black Friday cai sem nada quebrado: rebaixe e diga por quê); mudança que o usuário contou (verba cortada, troca de plataforma, férias); rastreamento aceso deixa conversão, tráfego e canais em suspenso ("conferir a tag primeiro"); aprovação e conversão caindo juntas são um problema, não dois. Nunca promova a verde sem dizer o que explicou. Mais da metade em vermelho: confira calendário e data da leitura.

Primeiro passo de 15 minutos: loja parada, pedido de teste e pedidos da plataforma que a Adstart não recebeu; pagamento, aprovação por meio de pagamento; tráfego, pagas contra orgânicas; conversão, rastreamento e depois funil; rastreamento, pedidos do dia no GA4 contra a plataforma; mídia, se a conversão também caiu é o site; entregabilidade, qual campanha concentrou; CRM parado, status das campanhas (pausada, audiência zerada, template despublicado); estoque, o produto está em campanha ou vitrine? Causa só entra se alguém conferiu. Aprofundar em `references/analises.md` e `references/catalogo-e-cdp.md`.

**Entrega**: frase de abertura (N vermelho, amarelo, verde, sem leitura; a que mais preocupa); tabela por gravidade (loja, receita 7 dias, contra 4 semanas, conversão, MER, projeção, por quê); cada vermelho e amarelo com número, o que conferir e onde aprofundar; verdes em uma linha; sem leitura e o que conectar; notas (janela, limiares, metas, modo de dados, sinais rebaixados). **Agência**: abre com "Uso interno da agência; reúne vários clientes e não vai a nenhum deles"; **nada somado**, sem média nem ranking; fecha com "Por onde começar hoje" (até 5 itens: loja, o quê, quem). **Grupo**: seção "O grupo"; taxas de verticais diferentes sem ranking. Em Modo 3, só CRM parado, ruptura e feed, dito. Ofereça a rotina uma vez: toda segunda, ou todo dia útil em data forte.

## 7. Review da carteira: próximas horas e próxima verba

Último mês (ou trimestre) fechado contra o anterior de mesmo tamanho, igual para todas as lojas. Dono com uma loja: é o review de performance. Uma rodada de perguntas: agência, horas disponíveis e renovações próximas; grupo, verba total e o que já está decidido (lançamento, liquidação, marca em pausa).

Por loja: review de performance do período (`references/analises.md`), resultado de CRM quando houver, metas e **andamento** (pelo MCP: campanhas ativadas, pausadas e criadas no período, templates publicados; mais o que o usuário contar sobre o que espera quem e desde quando; sem isso, "andamento não registrado"). Uma tabela e três frases por loja.

### 7.1 Metas

- Atingimento = realizado ÷ meta: **atingida** a partir de 100%, **perto** de 90% a 100%, **abaixo** sob 90%. Teto ou "menor é melhor": **dentro** até 100%, **perto** até 110%, **acima** depois.
- **Coerência** (tolerância 2%): canais somando mais que a loja (Meta e Google ficam fora da soma: reportam a própria versão); receita ÷ gasto diferente da meta de MER; marcas somando diferente do grupo; meta acima de 1,5× o melhor mês. Mostre a conta; o "abaixo" não é falha de execução.
- **Meta primeiro, variação depois**: +4% a 81% da meta está pior que −3% a 102%. Variação marcada como ruído é "estável".
- Toda prioridade tem número e renúncia. No máximo 5 decisões no topo.

### 7.2 Agência (interno)

| Saúde | Quando |
|---|---|
| em crescimento | metas atingidas ou perto, trabalho andando |
| estável | sem meta ou resultado estável, trabalho andando |
| atenção | resultado abaixo **ou** trabalho parado há mais de 14 dias |
| em risco | abaixo **e** parado; ou cliente sem responder há mais de 30 dias; ou queda de receita em dois períodos seguidos em algo que a agência opera |

Cada classificação com a evidência e a data. Risco é do relacionamento, não da loja. Abaixo por meta incoerente = "meta a rever com o cliente". Parado esperando a agência vai para a prioridade; esperando o cliente, para a próxima conversa. Cliente sem CRM: trabalho parado se mede pelo combinado; não ter CRM não é atenção nem risco.

**Prioridade do próximo mês**: por cliente, a próxima entrega de maior valor **dentro do contrato**, com R$ por mês e premissa (ou "a dimensionar"), chance (alta: só da agência; média: aprovação do cliente; baixa: dev, outra agência, acesso), esforço e dependência. Ordem: valor × chance ÷ esforço; o primeiro item de conta em risco entra entre os três primeiros; pendência da agência antes de frente nova no mesmo cliente. Com capacidade informada, corte onde as horas acabam. Cliente sem CRM: acompanhamento e, se houver número, uma linha "propor o CRM". Contagem pode ("3 em risco"); comparação, média e soma entre clientes, não. Feche com o assunto da próxima conversa com cada cliente e os padrões do método.

### 7.3 Grupo

**Contribuição** em pontos = (receita da marca no período × dias do anterior ÷ dias do período − receita da marca no anterior) ÷ receita do grupo no anterior. Ao lado, parte da receita e parte do gasto (63% do gasto com 55% da receita é pergunta de verba, não resposta). Uma frase por marca com peso, contribuição, meta e causa. MER do grupo só com gasto completo em todas.

**Verba**, na ordem: (1) restrição antes de verba: checkout, pagamento ou estoque quebrados não recebem mais; (2) marginal antes de médio: sem ROAS marginal, proponha teste (mover 10% a 15% por duas semanas e medir o MER das duas), não realocação; (3) ponto de equilíbrio por marca: MER mínimo = 1 ÷ margem (MER 5 com margem 25% rende mais por real que MER 6 com 15%); (4) sobreposição acima de 30%: subir verba nas duas ao mesmo tempo compra a venda de uma com o gasto da outra; (5) gasto sem leitura fica fora até conectar. Tabela: atual, proposta, motivo, o que medir, quando rever (sem verba total, em pontos percentuais).

**Pessoas**: o que uma marca tem, a outra copia antes de criar (origem e o que adaptar: voz, oferta, produtos); automação básica faltando em qualquer marca vem antes de sofisticação em outra. Marca sem CRM: o resultado da irmã com CRM é evidência, sem prometer igual. **Entre marcas**: clientes em comum, cross-sell, colisões e descadastro depois, exceções de política usadas (repetida em toda marca = política a rever); cada item com fonte ou "não medido". Decisão: o que muda, número, renúncia, quem decide, quando rever; política muda só como proposta.

Estrutura. Agência: aviso interno · Resumo (5 a 8 frases) · Decisões · Carteira (cliente, CRM, saúde, meta, variação, entregue, parado com quem e desde quando, próximo passo; sem total) · Por cliente · Prioridade · Contas em risco · Padrões do método · Sem leitura · Premissas. Grupo: Resumo · Decisões · Grupo contra a meta · Marcas · Verba · Time e CRM · Entre marcas · Sem leitura · Premissas.

Armadilhas: refazer o review de cada loja; priorizar pela maior loja; somar alavancas; receita de plataforma como receita de canal; mover verba para o maior ROAS médio; risco sem evidência datada; trecho interno em entrega de cliente.

## 8. Relatório executivo de duas páginas

Para quem decide e não opera (cliente da agência, diretoria, sócios): batemos a meta, por quê, o que você precisa de mim. Organiza o que os reviews do período calcularam; nada de análise nova nem número sem fonte. Mês ou trimestre fechado. Pergunte uma vez quem lê e o que precisa estar na pauta. Quem envia é o usuário.

- **Metas**: grupo → loja → canais → CRM; primeira linha é a receita da loja. Meta, realizado, situação em palavra, atingimento ("menor é melhor": o valor). Origem em uma linha. Incoerência com a conta, sem culpa. Sem meta: a seção diz "não há meta registrada", mostra realizado, anterior e p50 e pede a definição, sem sugerir valor. Canal de plataforma: realizado na versão da plataforma. Loja sem CRM: sem linha de CRM.
- **O que explica**: até 3 causas, cada uma com número e frase para leigo, da ponte de receita e da restrição; resultado bom também.
- **O que fizemos**: entregas com data e resultado ou "ainda sem leitura, primeira medição em [data]"; rascunho é "criado, aguardando ativação"; sem registro, pergunte.
- **Próximo período**: 3 a 5 itens, cada um com o que se espera. **O que precisamos de você**: aprovação, acesso, verba, meta, resposta, com prazo e o que trava; ou "nada pendente de você".
- Receita de CRM e receita do Email no GA4 são a mesma venda: use uma e diga qual.

```markdown
# Relatório de [período]: [Loja]
[agência] Preparado por [agência] para [loja] · [período]
## 1. Resumo                     5 a 8 frases: receita e quanto da meta; 1º e 2º fator; feito; vem; depende de quem lê
## 2. Metas                      Indicador | Meta | Realizado | Atingimento | Situação | Período anterior | Setor (p50)
## 3. O que explica o resultado  até 3 causas com número + ponte de receita em reais
## 4. O que fizemos no período   Data | Entrega | Situação | Resultado até agora   ([dono] "O que foi feito")
## 5. Próximo período
## 6. O que precisamos de você   O quê | Por quê | Até quando | O que trava sem isso
## 7. Fora do nosso escopo, mas vale saber   [agência, se a maior alavanca está fora do contrato]
```

**Grupo**: Resumo (meta do grupo, marca que puxou e que segurou em pontos, MER, decisão principal, o que vem, o que depende da direção) · Metas do grupo · Marcas (tabela e meia página por marca, sem ranking entre verticais) · Decisões (decidido ou proposta, quem decide, rever em) · Entre marcas · Próximo período. Para o responsável de uma marca: modelo de loja com "a marca no grupo". **Agência, "relatório de todo mundo"**: um por cliente, um de cada vez, cada um lendo só a própria loja.

Texto: duas páginas (grupo: uma mais meia por marca); se passou, corte análise, nunca metas nem pedidos. MER explicado na primeira vez; evite CTR, CPM, bounce. R$ com separador de milhar, arredondado para mil acima de R$ 100 mil; percentual com 1 casa (0 no resumo). Sem adjetivo, desculpa nem promessa. Meta não batida na primeira frase, com quanto faltou e a causa.

**Checklist antes de entregar** (1 e 2 bloqueiam):

1. Muro: nenhuma outra loja da carteira (nome, nome do cliente, domínio do site). No grupo, só as marcas do grupo.
2. Nada interno: playbook, carteira, saúde da conta, conta em risco, margem do contrato, uso interno, review ou radar da carteira.
3. Resumo com 5 a 8 frases, e todo R$ do resumo reaparece igual no corpo.
4. Seções presentes. Loja: resumo, metas, o que explica, o que fizemos, próximo, precisamos. Grupo: resumo, metas, marcas, decisões, próximo.
5. Metas com tabela, ou "não há meta registrada".
6. Nenhum email, telefone ou CPF.
