---
name: adstart-campaign-review
description: 'Faz o review de desempenho das campanhas de CRM de uma loja na Adstart lendo pelo MCP as métricas por campanha (message_campaign_metrics), os pedidos (ecommerce_orders, para receita atribuída com janela explícita) e o benchmark (benchmark_snapshots), compara com as metas do brief e da estratégia, aponta alertas de entregabilidade (bounce, reclamação, descadastro, entrega), fecha testes A/B com significância e escreve `review-{loja}-{período}.md` com o que manter, o que ajustar e o que parar. Use sempre que o usuário perguntar como foi, como está indo ou quanto rendeu uma campanha, jornada, disparo, email, WhatsApp ou fluxo da Adstart, pedir relatório, resultado, taxa de abertura/clique/entrega, receita de CRM, ROI de campanha, qual variante ganhou, se vale continuar ou pausar, ou um comparativo com benchmark, mesmo que não diga "review" nem "MCP". Só leitura - nunca executa actions; pausar ou editar campanha é do adstart-journey-builder.'
---

# Review de campanhas (adstart-campaign-review)

Uma campanha só vira aprendizado quando alguém senta, lê os números contra a meta que foi escrita no brief e decide o que fazer com cada peça. Esta skill é esse ritual: trazer as métricas reais do MCP, compará-las com a meta e com o benchmark, calcular receita atribuída com premissas às claras, fechar os testes A/B com rigor proporcional ao tamanho da amostra, e deixar escrito o que manter, ajustar e parar. O resultado alimenta o dossiê (`adstart-business-360`) e a estratégia (`adstart-crm-strategy`) do próximo ciclo.

Camada 4 do plugin `adstart-crm`: **só leitura**. Nenhuma action do MCP é executada, mesmo que o usuário peça "já pausa essa campanha": anote como recomendação e aponte o `adstart-journey-builder`.

## Antes de começar

Leia uma vez por sessão: `../../shared/mcp-fontes.md` (exportações assíncronas, datas UTC com `Z`, `statuses` explícitos), `../../shared/message-brief.md` (onde estão metas, UTM e data do review) e `../../shared/formato-dossie.md` (seção 9, linha de base; num dossiê declarado ou importado, a "linha de base externa" traz ferramenta, período e base, e a comparação com a Adstart diz que janela de atribuição mudou). Depois `references/extracao-mcp.md` (código com `return` projetado e as colunas reais dos CSVs) e `references/analise.md` (limiares, atribuição, A/B, benchmark, template do review).

## Fluxo

### 1. Escopo

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Use o `businessId` e o `slug` dela.
2. Defina o **período** (padrão: últimos 30 dias; para uma campanha específica, do `firstSentAt` até hoje) e as **campanhas** (todas ativas e pausadas, ou as que o usuário citou). Converta para UTC com `Z`.
3. Reúna as **metas**: brief (`brief-<slug>-<campanha>.md`, seção Objetivo e Rastreamento), estratégia (`estrategia-<slug>.md`) e dossiê seção 9 (linha de base da loja). Sem meta escrita, use o benchmark e os limiares de `references/analise.md` e diga isso no review.
4. Crie `adstart-crm-workspace/<slug>/review-<periodo>/` para os CSVs.

### 2. Extrair (duas chamadas de `execute` + download)

Primeira chamada (código na seção 1 da referência), tudo projetado:

- `list_message_campaigns` **sempre com `statuses` explícitos** (`["active","paused","in-edition"]`; inclua `deleted` só para nomear campanhas que têm métrica mas sumiram da lista): id, nome, status, trigger, scheduling, `audienceId`, `firstSentAt`, `utmConfig`.
- `get_message_campaign_graph` das campanhas em análise: templates de cada nó (`emailTemplateId`) e nós A/B, para ligar variante a template.
- Exportações: `message_campaign_metrics` com `groupBy` `campaign`, `campaign_day` e `campaign_event_type`; `message_campaign_events`; `ecommerce_orders` com `status: "PAYMENT_APPROVED"` cobrindo o período **mais** a janela de atribuição; `benchmark_snapshots` dos últimos 12 meses.

Segunda chamada: `check_resource` de todos os `requestId`; baixe os CSVs em até 10 minutos. Guarde os `requestId` e a hora da listagem: o inventário de campanhas varia entre chamadas e o review precisa dizer o que viu.

Quando o review é de **uma campanha só**, filtre as exportações por `messageCampaignId` e use `firstSentAt` como início. Quando é o **ritual mensal**, compare o período com os 30 dias anteriores (segunda rodada de exportações) para que "caiu" e "subiu" tenham base.

### 3. Calcular

Com os CSVs na pasta, calcule (fórmulas e código em `references/analise.md`):

- **Funil por campanha**: enviados → entregues → abertos → clicados, com `delivery_rate`, `open_rate`, `click_rate` (frações 0 a 1 no CSV; apresente em %), CTOR (cliques ÷ aberturas), `bounce_rate`, `complaint_rate`, `unsubscribe_rate`. Nome da campanha vem da listagem; id sem nome = campanha deletada ou em edição (diga isso).
- **Tendência por dia** (`campaign_day`): queda de abertura ao longo de uma jornada contínua indica fadiga ou lista velha; pico de bounce num dia indica importação ruim.
- **Clique por link** (`click_link` dos eventos `email-clicked`, com o wrapper `awstrack.me` decodificado): qual CTA leva o clique e quais links ninguém usa.
- **Bounce por tipo e domínio** (`bounce_type`, `bounce_sub_type`, `email_domain`): hard bounce concentrado num domínio = lista comprada ou typo; soft em massa = reputação.
- **WhatsApp**: os eventos `whatsapp-sent/delivered/read/reacted` existem no CSV de eventos, mas não entram nas taxas de `message_campaign_metrics` (email-first) e boa parte vem sem `message_campaign_id`. Conte entregues e lidos à parte e diga a limitação.
- **Receita atribuída**: pedido aprovado cujo `user_email` clicou (`email-clicked`) na campanha até **7 dias antes** do `order_time` (janela padrão; o brief pode definir outra). Último clique antes do pedido leva a atribuição; cada pedido conta uma vez. Abertura não atribui (pixel inflado por Apple Mail Privacy). Receita = soma de `order_total_value`; diga se inclui frete. Reporte também o número de pedidos e o ticket, e um intervalo (janela de 3 e de 14 dias) para mostrar a sensibilidade à premissa.
- **Testes A/B**: variantes = templates distintos (`email_message_template_id`) abaixo do nó `abTestVariantsCount` do grafo. Compare a métrica de decisão do brief (clique, ou pedido atribuído) com o teste z de duas proporções; declare vencedor só com p < 0,05 **e** amostra mínima por variante (tabela na referência). Abaixo disso, "sem diferença detectável; continuar o teste até N por variante".
- **Benchmark**: `benchmark_snapshots` devolve percentis por `metric_key` e setor; **não há métrica de email nele** (verificado: só AOV, ROAS, CAC, custo por ação de Facebook/Google, taxa de conversão de sessão do GA4). Use-o para contextualizar ticket médio e conversão de sessão; para abertura/clique/bounce use os limiares de `references/analise.md`, declarando a fonte. Atenção: para métricas em que menor é melhor (CAC, custo por ação, percentual de mídia), `p90_value_mean` é **menor** que `p50`: os percentis são ordenados por "melhor", não por valor.

### 3b. Coleta e audiências da CDP

Quando `cdp-<slug>.md` existe: taxa de resposta de cada formulário (envios → respostas, pela campanha que o enviou), preenchimento por campo antes e depois (código de `../adstart-cdp-model/references/inventario.md`, só percentuais), e a receita das audiências da CDP contra as de RFM equivalentes. Meta de coleta não atingida em 60 dias: recomendação é trocar momento ou incentivo, não acrescentar perguntas.

### 4. Alertas (não negociáveis)

Marque em vermelho, com a ação, qualquer campanha com: `bounce_rate` > 2%, `complaint_rate` > 0,1%, `unsubscribe_rate` > 0,5% por envio, `delivery_rate` < 97%, abertura < 10% em base própria, ou envio sem clique nenhum com mais de 500 entregues. Esses limiares são os que os provedores usam para degradar reputação; passar deles custa a entregabilidade de todas as campanhas, não só da que errou. Recomende pausar quando bounce ou reclamação estourarem, e aponte o `adstart-journey-builder` para executar.

### 5. Escrever `review-<slug>-<periodo>.md`

Template completo na seção 6 de `references/analise.md`. Em resumo: resumo executivo (3 decisões), tabela por campanha (funil, meta, benchmark/limiar, status), alertas, receita atribuída com premissas, resultado dos A/B, clique por link, **o que manter / o que ajustar / o que parar** (uma linha por campanha, com o número que justifica), aprendizados a gravar de volta (dossiê seção 9: novos valores de linha de base; estratégia: metas revisadas; brief: variante vencedora e próximo teste) e fontes (`requestId`, hora da listagem, período, janela de atribuição). Número sem origem não entra; estimativa sem premissa não entra.

### 6. Quando revisar

- Disparo único (`scheduling: once`): D+3 para entregabilidade e clique, D+10 para receita (janela de 7 dias fechada).
- Jornada contínua (boas-vindas, carrinho, pós-compra, rastreio): semanal nas 4 primeiras semanas, depois mensal; a tendência por dia importa mais que a média.
- Teste A/B: só quando as duas variantes atingirem a amostra mínima, ou na data limite do brief (aí "sem vencedor" também é resultado).
- Alerta de reputação (bounce, reclamação): no mesmo dia; não espere o ritual.

### 7. Entregar

Mostre no chat o resumo executivo e a tabela "manter / ajustar / parar". Diga onde está o review e os CSVs, o que não deu para medir (WhatsApp sem campanha, benchmark sem email, pedidos sem email) e qual skill executa cada recomendação (`adstart-journey-builder` para pausar/ajustar nós, `adstart-email-template` para refazer a peça, `adstart-audience-builder` para limpar a audiência, `adstart-knowledge-base-curator` para um cupom que gerou dúvida no atendimento).

## Armadilhas verificadas (16 out 2026, em conta de teste)

- `benchmark_snapshots` não traz métricas de email ou WhatsApp; `dimension_type` só `sector`. Não prometa "benchmark de abertura do setor".
- Taxas em `message_campaign_metrics` são frações (0,5 = 50%). `account_timezone_day/month/year` só vêm preenchidos em `campaign_day`; em `campaign` e `campaign_event_type` vêm `\N`.
- `message_campaign_events` mistura email (`origin: aws`) e WhatsApp (`origin: meta`); parte dos eventos vem sem `message_campaign_id` (envios de teste e WhatsApp; no teste foram 77%): meça a proporção e diga no review. `full_timestamp` vem como `YYYY-MM-DD HH:MM:SS` sem fuso: trate como UTC e diga isso.
- `click_link` pode vir embrulhado em `awstrack.me/L0/<url codificada>/...`: decodifique (`urllib.parse.unquote`) antes de agrupar.
- Campanha com métrica e sem nome na listagem: provavelmente `deleted` (a listagem padrão não traz) ou `in-edition`. Repita `list_message_campaigns` com `statuses: ["deleted"]` só para nomear.
- Não existe `get_message_campaign`; o grafo (`get_message_campaign_graph`) devolve `campaign`, `flowNodes` (com `emailTemplateId`, `booleanDecisionFilter`, `utmConfig`) e `edges`.
- `ecommerce_orders` com `\N` em `user_email` não atribui; informe quantos pedidos ficaram fora.

## Referências

- `references/extracao-mcp.md`: código das duas chamadas, colunas reais de cada CSV e formatos de arquivo.
- `references/analise.md`: fórmulas, limiares, atribuição, teste A/B, leitura do benchmark e template do review.
- `evals/evals.json`: prompts de teste.
