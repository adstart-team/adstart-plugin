---
name: adstart-business-360
description: 'Monta o dossiê 360 de uma loja cliente da Adstart lendo tudo que o MCP da Adstart oferece (pedidos, itens, clientes, feed, estoque, navegação, GA4, campanhas, bases de conhecimento) e calculando localmente o que o MCP não agrega - RFM e os segmentos Campeão/Fiel/Novo/Em risco/Hibernando, ciclo e coortes de recompra, receita por categoria, produtos comprados juntos, sazonalidade própria por mês/dia/hora, SKUs parados e em ruptura, vazamentos do funil, objeções do atendimento - e entrega `dossie-{loja}.md` com oportunidades de CRM ranqueadas por receita potencial e premissas explícitas. Use sempre que o usuário pedir um diagnóstico, raio-x, dossiê, análise 360, análise de base, segmentação RFM, oportunidades de CRM, "por onde começo o CRM", "o que a loja tem de dado" ou "quanto dá para ganhar com recompra/reativação" de um business da Adstart, mesmo que não diga "dossiê" nem "MCP". É a primeira skill do plugin adstart-crm e a entrada das demais. Só leitura - nunca executa actions do MCP.'
---

# Dossiê 360 da loja (adstart-business-360)

Esta skill faz o trabalho que um gestor sênior de CRM faria na primeira semana em uma loja nova: olhar a operação inteira, descobrir onde está o dinheiro que a base já tem (recompra, reativação, cross-sell, carrinho, ruptura) e sair com uma lista de oportunidades em ordem de valor, cada uma com premissa explícita e a skill que a executa. O resultado é o **dossiê** (`dossie-<slug>.md`), contrato de entrada de todas as outras skills do plugin `adstart-crm`.

Tudo é **leitura**. Nenhuma action do MCP (`create_*`, `update_*`, `delete_*`) é executada aqui, mesmo que o usuário peça "já cria a audiência": anote como próximo passo e aponte a skill certa.

## Antes de começar

Leia uma vez por sessão (caminho relativo a esta pasta):

- `../../shared/mcp-fontes.md`: o que cada capability devolve e os quirks (datas UTC com `Z`, exportações assíncronas com URL de 10 minutos, valores aceitos de `groupBy`, respostas sem paginação).
- `../../shared/rfm-e-segmentos.md`: a definição única dos segmentos, que o script implementa.
- `../../shared/formato-dossie.md`: o template do dossiê, seção por seção.
- Se já existir `dossie-<slug>.md` com `origem: declarado` (escrito por `adstart-crm-import` para quem conhece a loja e não quis esperar as exportações), esta skill **completa** em vez de substituir: ver "Dossiê declarado" em `formato-dossie.md` e o passo 6 abaixo.

Quando chegar na análise e nas oportunidades, abra `references/analises.md` e `references/oportunidades.md`.

## Fluxo

### 1. Business e escopo

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Não presuma a loja. Guarde `businessId`, `name`, `websiteUrl` e `slug`.
2. Defina o período: padrão **24 meses** de pedidos (sazonalidade precisa de 12 meses completos; coortes de 180 dias precisam de folga), **90 dias** de navegação e campanhas. Data de referência = hoje. Se o usuário pediu outro recorte, use o dele.
3. Crie a pasta de trabalho `adstart-crm-workspace/<slug>/data/` na pasta atual. Se já existir um `analysis.json` de hoje, pergunte se quer reaproveitar em vez de exportar tudo de novo (exportações grandes levam minutos).

### 2. Descobrir as fontes

Uma chamada de `execute` que dispara **todas** as exportações e, em paralelo, lê as queries leves (feeds, estoque página 1, campanhas, audiências, tags, bases de conhecimento + qualidade). Código pronto em `references/extracao-mcp.md`, seção 1. Projete o `return`: só `requestId`/`status` das exportações e resumos das queries.

Registre, antes de analisar, o que existe e o que não existe (tabela "Fontes" do dossiê). Fontes que costumam faltar: GA4 (sem credencial), estoque (`total: 0`), conversas de atendimento (não existe no MCP). Uma fonte faltando não trava o dossiê; a seção correspondente diz "Não disponível: motivo".

### 3. Extrair

1. Segunda chamada: `check_resource` para cada `requestId` (seção 2 da referência). Enquanto algum estiver `queued`/`processing`, espere alguns segundos e cheque de novo; **não dispare a exportação outra vez**.
2. Baixe os CSVs dentro dos 10 minutos de validade:

```bash
python3 scripts/download_exports.py adstart-crm-workspace/<slug>/data ecommerce_orders="<url>" ecommerce_order_products="<url>" customers="<url>" product_feed_items="<url>" navigation_summary="<url>" navigation_event_type="<url>" navigation_url="<url>" message_campaign_metrics="<url>"
```

3. Salve os JSONs das queries com os nomes que o script espera (`inventory.json`, `campaigns.json`, `knowledge_bases.json`), nos formatos da seção 3 da referência. Estoque é paginado (50 por página): pagine dentro do `execute` e grave o JSON inteiro.
4. Se o usuário tiver um mapa de categorias (`product_id,category`), salve como `data/categories.csv`; os itens de pedido do MCP não trazem categoria.

### 4. Analisar

```bash
python3 scripts/analyze_store.py adstart-crm-workspace/<slug>/data --as-of AAAA-MM-DD
```

Gera `analysis.json` (tudo), `analysis.md` (tabelas prontas) e `rfm_per_customer.json` (segmento por cliente, para a skill de audiências) na pasta `adstart-crm-workspace/<slug>/`. Opções úteis: `--window-days` (janela de estoque e comparação, padrão 90), `--order-tz-offset` (padrão -3: `order_time` em UTC, loja em Brasília; se as horas de pico saírem estranhas, teste 0), `--min-pair-count` (padrão 3), `--categories`. Se `adstart-crm-workspace/<slug>/segment-rules.json` existir (cortes e nomes de segmento da própria loja, escritos por `adstart-crm-import`), passe `--segment-rules adstart-crm-workspace/<slug>/segment-rules.json`: o RFM sai com os cortes do usuário e o `analysis.md` mostra o nome dele com o do plugin entre parênteses ("VIP (Campeão)"); sem o arquivo, valem os cortes de `shared/rfm-e-segmentos.md`.

Leia `analysis.md` inteiro e depois `references/analises.md` para interpretar: o que é sinal e o que é ruído em base pequena, quando o ciclo de recompra padrão (60 dias) foi usado, o que fazer quando o rastreamento não captura carrinho. Confira à mão os três números que mais pesam (receita total, nº de clientes compradores, % de receita de recompra) contra o CSV; um `status` fora da família aprovada ou um `order_total_value` em centavos muda tudo.

### 5. Complementar o que o script não vê

O script é determinístico; o julgamento é seu:

- **Sazonalidade**: cruze os meses e dias de pico com `../../shared/calendario-varejo-br.md` e diga quais datas explicam os picos e quais datas fortes do varejo a loja ainda não usa.
- **Voz do cliente**: o script classifica as bases de conhecimento por tema; você lê as 5 mais fracas (`weakest_bases`) e as promessas encontradas (frete grátis acima de X, parcelamento, troca) e traduz em objeções que as peças precisam responder.
- **CDP** (seção 13): o inventário dos objetos diz o que a loja já sabe dos clientes além do pedido (perfil, entidades como criança, pet, veículo) e o que falta para a vertical (`../../shared/cdp-por-vertical.md`); campo preenchido em mais de 30% da amostra já sustenta audiência; lacuna ★ vira oportunidade para `adstart-cdp-model`. Campo sensível existente entra como "confirmar base legal", nunca como oportunidade.
- **Campanhas**: o inventário mostra o que a loja já tem ativo. Jornadas básicas ausentes são oportunidade, e duas são **base obrigatória** que a estratégia propõe sempre que faltam: **status de pedido** (aguardando pagamento, aprovado, despachado, entregue, cancelado; procure campanhas ativas com nome de status, porque não há gatilho nativo) e **carrinho abandonado** (`trigger: cart`); depois boas-vindas, pós-compra, recompra e reativação; jornada ativa com bounce alto é alerta.
- **RFM nativo** (opcional, se o usuário quiser conferir): `preview_audience_customers` com o filtro `rfm` para cada categoria nativa devolve o `total`; compare com os segmentos do dossiê e registre a divergência (ver `../../shared/rfm-e-segmentos.md`).
- **Base pequena ou de teste**: feed com itens "E2E"/"teste", pedidos zerados, `customers` com `ltv` 0 em todos. Diga isso logo no resumo executivo; o dossiê de uma conta sem dados é um relatório de prontidão, não de oportunidades.
- **Campos que a camada "decidir" pede** (marcados "quando disponível" em `../../shared/formato-dossie.md`): preencha a **vertical / categoria principal da loja** e o **tipo de operação** (seção 3; `../../shared/tipos-de-operacao.md`), a **cobertura de canal** (% da base com email, telefone, opt-in de WhatsApp e de push; seção 4), os **produtos de recompra com ciclo por produto e marcação consumível/durável** (seção 6) e o **histórico de campanhas por data comercial com receita por email enviado** (seção 9), com o dado do CSV, do MCP ou do usuário; o que não houver fica como "Não disponível: motivo".

### 6. Escrever o dossiê

Siga `../../shared/formato-dossie.md` seção por seção, copiando as tabelas de `analysis.md` e escrevendo o texto por cima. Regras que fazem diferença:

- O **resumo executivo** responde "o que fazer primeiro e quanto vale". Quem lê só ele precisa sair com decisão.
- Toda estimativa tem a premissa ao lado, em itálico, e a lista completa fica na seção 12. As premissas padrão estão em `ASSUMPTIONS` no script; se o usuário informou margem, taxa de conversão histórica ou ticket alvo, recalcule com os números dele e diga que recalculou.
- **Oportunidades**: a tabela do script é o ponto de partida. Reordene se o contexto justificar (uma ruptura no produto-herói a 30 dias da Black Friday sobe para o topo mesmo com receita menor), remova o que não faz sentido para a loja e escreva um parágrafo por oportunidade do top 5 com o primeiro passo e a skill que executa. `references/oportunidades.md` tem o raciocínio de cada fórmula.
- **Dossiê declarado na pasta** (`origem: declarado`): complete, não substitua. Os números calculados entram em cada seção; o que o usuário declarou fica onde não houver dado calculado (vertical, promessas, datas que ele citou, jornadas na ferramenta anterior, linha de base externa); a tabela "Segmentos do usuário" fica e ganha a coluna "Tamanho calculado"; o cabeçalho vira `origem: declarado em dd/mm, calculado em dd/mm`; a seção 12 lista cada divergência relevante entre declarado e calculado ("C declarado 45 dias, observado 71; % de recompra declarado 35%, calculado 22%") e você as destaca no chat, porque é isso que o usuário experiente quer saber.
- Salve como `dossie-<slug>.md` na pasta atual e mostre ao usuário o resumo executivo e a tabela de oportunidades no chat.

### 7. Entregar

Relate em poucas linhas: onde está o dossiê, as 3 maiores oportunidades com valor, as fontes que faltaram e o que o usuário pode fazer para destravá-las (conectar GA4, mandar `categories.csv`, ativar o SDK de carrinho), e qual skill vem a seguir (`adstart-crm-strategy` para o plano; `adstart-audience-builder` se ele já quiser as audiências de uma oportunidade específica).

## Armadilhas conhecidas (verificadas em 16 out 2026)

- Datas sem `Z` são rejeitadas antes de executar. `navigation_event_metrics` só agrupa por `summary`, `event_type`, `url`, `utm_campaign`, `utm_source`; `message_campaign_metrics` por `campaign`, `campaign_day`, `campaign_event_type`, `campaign_day_event_type`.
- `list_message_campaigns` com `statuses` fora de {`active`, `paused`, `in-edition`, `deleted`} é rejeitado; sem `statuses` o total variou entre chamadas no mesmo dia (106 → 3). Registre o total e a hora no dossiê.
- `get_knowledge_base_quality` devolve `{ overallScore, pendingCount, bases[] }` na raiz, não dentro de `quality` como o schema diz.
- `ga4_data` falha com `No GA4 credentials found` quando o business não conectou o GA4: a exportação volta `status: "failed"` com `errorMessage`.
- Campanhas com métricas podem não aparecer em `list_message_campaigns` (deletadas ou em edição): o script mostra o id no lugar do nome.
- `customers` trouxe `orders_amount` e `ltv` zerados mesmo para clientes com pedido: nunca use esses campos para RFM; o script recalcula a partir dos pedidos.
- Nulos nos CSVs vêm como `\N`. O script trata; se for analisar à mão, lembre.
- Respostas sem paginação (`list_email_templates`, `list_knowledge_bases`, `list_message_campaigns`) e o `content` das bases estouram a tool: projete e corte (`slice`).

## Arquivos

- `scripts/analyze_store.py`: toda a análise (RFM, coortes, categorias, afinidade, sazonalidade, estoque, funil, voz do cliente, oportunidades). Só biblioteca padrão.
- `scripts/test_analyze_store.py`: testes com loja sintética (`python3 -I scripts/test_analyze_store.py`).
- `scripts/download_exports.py`: baixa as exportações pelas URLs assinadas.
- `references/extracao-mcp.md`: código de cada chamada e os formatos de arquivo que o script espera.
- `references/analises.md`: como interpretar cada seção e os limiares.
- `references/oportunidades.md`: fórmulas, premissas e como ranquear.
- `evals/evals.json`: prompts de teste da skill.
