# Análises: dossiê 360, review de desempenho e review de campanhas

Quando ler: diagnóstico, raio-x, RFM, oportunidades de CRM, "quanto dá para ganhar", "como foi o mês", "por que a receita caiu", "como foi a campanha", "qual variante ganhou", "vale continuar". Aqui estão o que medir, as fórmulas para o pandas no sandbox, os limiares e o formato de cada entrega.

## 0. Regras comuns

- **Só leitura.** "Já pausa" ou "já cria" vira recomendação; a execução segue `jornadas.md` ou `audiencias.md`, com pedido explícito e confirmação.
- **Modo de dados** (exportação, `check_resource`, polling e download em `mcp.md`). A entrega diz o modo na primeira linha das fontes: **Modo 1** lê os CSVs você mesmo (no `execute` com `tools.fetch_url`, ou no sandbox com pandas); **Modo 2** o usuário baixa os CSVs pelos links e arrasta na conversa; **Modo 3 (leve)** só queries que voltam na conversa. O Modo 1 pelo `execute` funciona em qualquer plataforma: é o padrão. Os cálculos abaixo estão em pandas; no `execute`, reproduza a mesma regra em JavaScript e devolva só agregados. Cada análise diz o que o Modo 3 entrega e o que fica de fora.
- **Fonte ausente não trava**: monte antes a tabela de fontes (ok / vazio / falhou com `errorMessage` / não consultado). `No GA4/Meta Ads/Google Ads credentials found` = integração não conectada.
- **Contexto da loja** (`contexto.md`): margem, ticket, ciclo de recompra, tipo de operação, metas, datas, segmentos próprios. O que faltar usa o padrão daqui e vira premissa escrita. Margem, conversão histórica ou meta informadas: recalcule e diga.
- **Confira à mão os três números que mais pesam** contra o CSV. `status` fora da família ou valor em centavos muda tudo.
- **Escrita**: número sem origem não entra; estimativa com premissa em itálico ao lado; seção sem dado fica "Não disponível: motivo" e o que destrava; R$ 12.345,67, percentuais com 1 casa, dd/mm/aaaa; depois de cada tabela, 1 ou 2 frases do que ela significa.
- **Base pequena ou de teste** (feed com "E2E"/"teste", pedidos zerados, poucas dezenas de sessões): vira **relatório de prontidão** (o que está conectado, o que integrar, em ordem do que destrava mais), dito na primeira frase, sem R$. Com menos de 200 compradores, coortes e afinidade são ilustrativas; de 200 a 2.000, afinidade só nos 3 a 5 pares mais fortes.

```python
import pandas as pd, numpy as np
from math import sqrt, erfc
rd = lambda f: pd.read_csv(f, na_values=["\\N"], low_memory=False)      # nulos vêm como \N
utc = lambda s: pd.to_datetime(s, utc=True, errors="coerce", format="ISO8601")  # sem fuso = UTC; loja em UTC-3
def chave(df, em="user_email", ph="user_phone"):                         # cliente: email minúsculo; sem email, dígitos do telefone
    e = df[em].astype("string").str.strip().str.lower()
    p = df[ph].astype("string").str.replace(r"\D", "", regex=True) if ph in df else pd.Series(pd.NA, index=df.index)
    return ("e:" + e).where(e.fillna("") != "", ("p:" + p).where(p.fillna("") != ""))
APROV = {"PAYMENT_APPROVED", "INVOICED", "DELIVERED", "PARTIALLY_RETURNED"}
def p_valor(x1, n1, x2, n2):                                             # teste z de duas proporções, bicaudal
    p = (x1 + x2) / (n1 + n2); se = sqrt(p * (1 - p) * (1/n1 + 1/n2)) if 0 < p < 1 else 0
    return (1.0 if x1/n1 == x2/n2 else 0.0) if se == 0 else erfc(abs((x1/n1 - x2/n2) / se) / sqrt(2))
```

Pedidos: deduplique por `order_id` com o maior `updated_at` quando a coluna existe. Um cliente com dois emails vira dois.

---

## 1. Dossiê 360 da loja

A primeira semana de um gestor sênior de CRM: olhar a operação inteira, achar o dinheiro que a base já tem (recompra, reativação, cross-sell, carrinho, ruptura) e sair com oportunidades em ordem de valor, cada uma com premissa e primeiro passo.

### 1.1 Período e fontes

- Pedidos e itens: **24 meses** (sazonalidade pede 12 meses completos; coortes de 180 dias pedem folga). Navegação e campanhas: **90 dias**. Referência = hoje.
- Exportações: `ecommerce_orders`, `ecommerce_order_products`, `customers`, `product_feed_items`, `navigation_event_metrics` (`groupBy` `summary`, `event_type`, `url` com `limit: 300`), `message_campaign_metrics` (`groupBy: "campaign"`), `ga4_data` opcional.
- Queries: `list_product_feeds`, `list_product_inventory` (50 por página), `list_message_campaigns` com `statuses: ["active","paused","in-edition"]`, `list_audiences`, `list_customer_tags`, `list_knowledge_bases` (`content` cortado em 400), `get_knowledge_base_quality` (`overallScore`, `pendingCount`, `bases[]` na raiz), `list_knowledge_base_suggestions`.
- `customers` traz `orders_amount` e `ltv` zerados: **nunca use**; tudo sai dos pedidos.

### 1.2 Operação em números

Sobre pedidos aprovados (`order_total_value`, `order_shipping_value`, `payment_method_name`, `installments`, `order_origin`, `marketplace_name`, `address_state`): receita, pedidos, ticket, itens por pedido, frete médio e frete ÷ receita, compradores, pedidos por comprador, % com 2+ pedidos, **receita de recompra** (pedidos a partir do 2º de cada cliente ÷ receita), mix de pagamento, parcelamento médio e % parcelado, origem, top 5 UF, pedidos sem email nem telefone, últimos 90 dias vs 90 anteriores (pedidos, receita, clientes, ticket), contagem de todos os pedidos por status.

Leitura:
- Recompra abaixo de 20% da receita: loja de aquisição (CRM começa pela 2ª compra); 20 a 40%: comum; acima de 40%: relacionamento (proteger Campeões e Fiéis).
- 2+ pedidos abaixo de 15% é baixo para durável; consumível espera mais de 30%.
- Pedidos caíram 15%+ com clientes estáveis: ticket ou conversão; clientes caíram: aquisição. Diga qual.
- Sem contato acima de 5%: vazamento. Pix acima de 50% com pouco parcelamento: público sensível a preço; frete pesa mais que parcela. `PAYMENT_PENDING` acima de 20%: jornada de lembrete de pagamento.
- Registre **vertical** e **tipo de operação** (reposição, sazonal, durável/ticket alto, B2B, assinatura, catálogo curto) com o dado que sustenta.

### 1.3 RFM e segmentos

Por cliente: **R** = dias entre a referência (fim do dia) e o último pedido; **F** = pedidos distintos; **M** = Σ `order_total_value` (inclui frete; diga).

**Ciclo C** = mediana dos intervalos entre pedidos consecutivos de clientes com 2+ pedidos, mínimo 7 dias, só com **30+ recorrentes**. Senão, nesta ordem: ciclo do contexto; padrão do tipo de operação (reposição 45, sazonal 90, durável 180); **60 dias**. Sempre premissa. Consumível com C acima de 120 dias: pedidos fora do e-commerce ou base jovem.

| Segmento (nesta ordem; cada linha vale para quem não caiu nas anteriores) | Regra |
|---|---|
| Hibernando | R maior que 3 × C |
| Em risco | R maior que 1,5 × C |
| Campeão | F ≥ 3 e M no top 20% |
| Fiel | F ≥ 2 |
| Novo | F = 1 |

**RFM da plataforma ao lado.** `get_latest_rfm_analysis` traz, numa chamada, a contagem dos 10 segmentos nativos e as faixas de última compra, pedidos e valor de cada um (`mcp.md`). Mostre os dois lado a lado: o calculado manda na estratégia (usa o ciclo C da loja); o nativo é o que as audiências enxergam. Faixa nativa que contradiz o C (ex.: `atRisk` começando em 40 dias numa loja de C = 120) explica audiência grande demais.

**Alto valor** = F ≥ 3 ou M no top 20% (percentil 80, interpolação linear). Em risco com alto valor = `high_value_at_risk`; Hibernando com alto valor fica marcado. **Leads** = chaves de `customers` sem pedido aprovado, fora do RFM. **Scores 1 a 5** (descrição e audiência por faixa, não definem segmento): M por quintil, R por quintil invertido, F por faixa (1, 2, 3, 4 a 5, 6+).

```python
a = o[o.status.str.upper().isin(APROV)].copy(); a["cli"] = chave(a); a["t"] = utc(a.order_time); a = a.dropna(subset=["cli", "t"])
ref = pd.Timestamp(AS_OF + " 23:59:59", tz="UTC"); g = a.groupby("cli")
R = (ref - g.t.max()).dt.total_seconds() / 86400; F = g.order_id.nunique(); M = g.order_total_value.sum()
gaps = a.sort_values("t").groupby("cli").t.diff().dt.total_seconds().div(86400).dropna()
C = max(7, gaps.median()) if (F >= 2).sum() >= 30 else C_PADRAO
rico = M >= (M.quantile(0.8) if len(M) >= 5 else M.max())
seg = pd.Series(np.select([R > 3*C, R > 1.5*C, (F >= 3) & rico, F >= 2], ["Hibernando", "Em risco", "Campeão", "Fiel"], "Novo"), index=R.index)
n = len(M); m_sc = np.minimum(5, ((M.rank(method="min") - 1) / n * 5).astype(int) + 1); r_sc = np.minimum(5, ((n - R.rank(method="max")) / n * 5).astype(int) + 1)
```

Tabela por segmento: clientes, % da base, receita, % da receita, ticket (receita ÷ pedidos do segmento), recência e frequência médias, scores médios, alto valor.

**Segmentos próprios** (nomes e cortes no contexto, em dias ou ciclos): use os cortes dela e mostre "VIP (Campeão)" na primeira menção; política e jornada seguem o segmento Adstart correspondente (`estrategia.md`). Buraco entre cortes não se corrige sozinho: pergunte; até lá vale a regra Adstart.

Leitura: saudável é Campeão 5 a 10% da base com 25 a 40% da receita, Novo 20 a 40%, Hibernando abaixo de 40%. Hibernando acima de 50% com receita histórica relevante = comprou aquisição e não reteve; a oportunidade está em Em risco. `high_value_at_risk` vai para contato pessoal, não disparo. Leads mais numerosos que compradores: captura sem conversão; boas-vindas é a oportunidade.

**RFM nativo**: `preview_audience_customers` com `{ key: "rfm", operator: "and", conditions: [{ operator: "equal", value: CAT }] }`, uma categoria por chamada, lendo `total`. Correspondência aproximada: Campeão = `champion` (+ `cantLooseThem` recente); Fiel = `loyal` + `potentialloyalist`; Novo = `new` + `promising`; Em risco = `needsAttention` + `aboutToSleep` + `atRisk` + `cantLooseThem`; Hibernando = `hibernating`. Divergência grande: o nativo dimensiona audiência, o cálculo orienta a estratégia; registre. Limites do filtro: `audiencias.md`.

### 1.4 Recompra e coortes

- Dias entre 1º e 2º pedido: p25, p50, p75 e quantos voltaram. Recompra geral em 30/60/90/180 dias = clientes com 2º pedido até w dias ÷ compradores.
- Coortes pelo mês da 1ª compra, % com 2º pedido em 30/60/90/180 dias; célula vazia quando a idade da coorte (referência − dia 1 do mês) for menor que w + 31. Últimas 18.
- Tendência: com 6+ coortes maduras em 90 dias, média das 3 recentes vs das anteriores.

Leitura: p25/p50/p75 desenham a jornada de 2ª compra (toque útil, incentivo, última chamada); é o dado mais acionável em loja de aquisição. Coortes recentes piores: algo mudou (produto, frete, mix de aquisição); melhores: o que mudou funcionou e vira jornada. Recompra em 180 dias abaixo de 10% em categoria que deveria repetir: problema de produto ou experiência, não de CRM.

### 1.5 Produtos e categorias

Itens (`ecommerce_order_products`) só de pedidos aprovados. Valor da linha = `paid_price`; sem ele, `unit_price × quantity − discount_value`.

- **Categoria** não vem nos itens. Ordem: mapa `product_id → categoria` do usuário; `ecommerce_brand_id` quando metade dos itens tem marca (é id, não nome); primeira palavra do nome. O método vai para a entrega; marca ou heurística são aproximações.
- Receita, %, pedidos e unidades por categoria (top 15); top 10 produtos por receita e por pedidos com preço médio.
- **Entrada** = mais frequentes no 1º pedido de cada cliente; **recompra** = mais frequentes nos seguintes (top 5 cada).
- **Ciclo por produto** quando houver volume: mediana entre compras do mesmo produto pelo mesmo cliente; marque consumível ou durável. A reposição usa esse ciclo.

Sem CSV (ou para conferir): `list_product_recommendation_sales_performance` dá o top 100 por receita e unidades do período, só com `platformProductId`; o nome vem de `list_product_inventory` (`search` pelo id) ou do feed. Não dá entrada × recompra nem categoria.

Leitura: entrada vai nas peças de aquisição e boas-vindas; recompra move a reposição. Top 10 por pedidos e fora do top 10 por receita = âncora de ticket baixo; combine com um par de afinidade.

### 1.6 Afinidade

```python
b = itens[["order_id", "product_id"]].drop_duplicates(); N = b.order_id.nunique(); s = b.product_id.value_counts()
p = b.merge(b, on="order_id").query("product_id_x < product_id_y").groupby(["product_id_x", "product_id_y"]).size().rename("juntos").reset_index().query("juntos >= 3")
p["conf_ab"] = p.juntos / p.product_id_x.map(s); p["conf_ba"] = p.juntos / p.product_id_y.map(s)
p["lift"] = p.juntos * N / (p.product_id_x.map(s) * p.product_id_y.map(s)); p = p.assign(ordem=p.juntos * p.lift).sort_values("ordem", ascending=False)
```

Reporte também a % de pedidos com 2+ produtos. Leia lift, depois confiança, depois suporte. Lift abaixo de 1,2 é ruído; lift alto com 3 pedidos também. Campanha dedicada exige juntos ≥ 10; bloco "quem comprou também levou", ≥ 3. Confiança assimétrica dá a direção (A→B 60%, B→A 10%: quem comprou A recebe B). Menos de 20% dos pedidos com 2+ itens: cross-sell no pós-compra, não no carrinho.

### 1.7 Sazonalidade

- Índice mensal só com meses completos: receita média do mês do calendário entre os anos ÷ média de todos os meses completos; pico ≥ 1,2, fraco ≤ 0,8; mostre quantos anos entraram.
- Dia da semana: pedidos ÷ (total ÷ 7); hora: pedidos ÷ (total ÷ 24), top 3; ambos em hora local. Receita por ano.

Leitura: 1 ano só é fraco (uma campanha única parece sazonalidade). Pico 20 a 22h é B2C; 9 a 11h, B2B; pico entre 23h e 2h indica `order_time` já local: refaça sem converter. Cruze com o calendário (`calendario-e-ofertas.md`): maio Dia das Mães, junho Namorados ou inverno, novembro Black Friday; mês forte sem data é sazonalidade própria e merece campanha. Liste as datas fortes que a loja não usa.

### 1.8 Estoque e feed

Cruze `platformSkuId` com `ecommerce_product_sku_id` e, sem par, `platformProductId` com `ecommerce_product_id` (não garantido). Venda na janela = unidades aprovadas em 90 dias. Preço = `price_amount` do feed pelo `item_id`; senão o último `unit_price`.

- **Ruptura com demanda**: saldo ≤ 0 e venda na janela; venda perdida 30 dias = unidades ÷ 90 × 30 × preço.
- **Parado**: saldo maior que 0 sem venda na janela; valor = saldo × preço (caixa parado, não receita). Reporte a cobertura de preço.
- **Desconhecido**: `availableQuantity` null.
- Feed: inválidos (`validation_errors` ou status diferente de ACTIVE), itens de teste (e2e, teste, test, placehold, example.com no título ou marca), **utilizável** = itens − inválidos − teste ≥ 3.

Leitura: ruptura com demanda é a lista para compras e para "avise-me". Pouca cobertura de preço = feed não casa com a integração. Muito desconhecido = integração não sincroniza; não prometa nada que dependa de estoque. Feed não utilizável: sem vitrine automática nas peças.

### 1.9 Funil, navegação e campanhas

- Linha `summary` ("all" ou a única): sessões → produto → carrinho → checkout → compra; o **maior salto** é a menor taxa. Faixas: 40 a 60%, 8 a 15%, 40 a 60%, 50 a 70%.
- Sem eventos de carrinho, checkout ou compra, o SDK só vê pageview e produto: sem funil de compra e sem carrinho abandonado. Vazamento número 1.
- Top URLs sem query string; app e admin são tráfego interno.
- Campanhas: abertura e clique ponderados (Σ ÷ Σ entregues). Com 50+ enviados: bounce acima de 2% = lista suja (sunset antes de reativação em massa); reclamação acima de 0,1% = pressão de contato; abertura abaixo de 15% ou clique abaixo de 1% = assunto ou segmentação.
- Jornadas: **status de pedido** (sem gatilho nativo; procure ativas com nomes de status) e **carrinho abandonado** (`trigger: cart`) são base obrigatória; depois boas-vindas, pós-compra, recompra, reativação. Pausada conta como ausente.
- **Alcance por etapa** de cada jornada ativa: `get_message_campaign_flow_node_impact` (pessoas por nó; ignore se `hasSimulatedTasks`). Queda grande entre a entrada e o 1º envio = filtro de decisão ou espera cortando a jornada.
- **WhatsApp**: `get_business_message_insights` do período dá gasto, enviados, pedidos e receita atribuídos e ROI, pela regra da Adstart (diga qual).
- **Sobreposição**: `get_message_campaign_priority_configuration` com `enabled: false` e várias contínuas ativas = o mesmo cliente pode receber carrinho, pós-compra e reativação no mesmo dia.
- Histórico por data comercial: campanhas com `firstSentAt` na janela da última Black Friday, Dia das Mães, Natal, com resultado; com atribuição (3.4), **receita por email enviado** como linha de base.

### 1.10 Voz do cliente

**Com casos de atendimento** (`list_cases`, flag `AI_SUPPORT`): os temas vêm das categorias dos casos dos últimos 90 dias (Pareto, `atendimento.md` seção 4) e de uma amostra de primeiras mensagens dos clientes (bloco 4.3, mascarado). É a voz do cliente de verdade: o que pergunta antes de comprar vira PDP e peça; o que reclama depois vira operação. As bases entram como segunda fonte.

**Sem casos**, os temas vêm das bases. Classifique cada base pelo tema com mais palavras-chave em nome, propósito, palavras-chave e conteúdo (sem acento; no nome vale 3): escolha do produto (tamanho, medida, numeração, compatível, voltagem, dimens, qual modelo), troca e devolução, frete e prazo, pagamento (pix, boleto, parcel, juros), rastreio e atraso, cancelamento e reembolso, qualidade e garantia (defeito, quebrou, não funciona, vencid, garantia), confiança no site (golpe, cnpj, segur), promoção e cupom, atendimento e institucional, informação de produto, outros.

- Por tema: bases, nota média, exemplos. As 5 de nota mais baixa vão para `bases-de-conhecimento.md`; duplicadas (mesmo nome, conteúdos diferentes) confundem a IA.
- **Promessas** por regex: `frete\s+gr[áa]tis[^.\n]{0,60}?r\$\s?(\d+[.,]?\d*)`, `(\d{1,2})\s?x\s+sem\s+juros`, `(\d{1,3})\s+dias\s+(?:corridos\s+)?(?:para|de)\s+(?:troca|devolu)`. Sem promessa achada nem na seção 5 do contexto, as peças não prometem.
- Leitura: escolha do produto = guia de escolha; frete/prazo = barra de benefícios com a regra real; confiança = prova social. Sugestões pendentes completam a leitura (conte pela lista: `pendingCount` já veio 0 com pendências).

### 1.11 CDP e cobertura de canal

% da base com email e telefone (`customers`); opt-in de WhatsApp e push pela CDP via `preview_audience_customers`, ou do contexto: decide se WhatsApp pode ser o primeiro canal. Inventário da CDP e lacunas da vertical: `catalogo-e-cdp.md` (campo com mais de 30% de preenchimento já sustenta audiência; lacuna vira oportunidade de esforço baixo; campo sensível = "confirmar base legal"). Pedidos de ERP ou loja física ficam em objetos da CDP: se forem relevantes, converta para `order_id, order_time, status, order_total_value, user_email, user_phone`, concatene antes do RFM e registre.

### 1.12 Oportunidades ranqueadas

Cada linha: quem, quantos, quanto vale, premissa, esforço, primeiro passo. Ticket do segmento; sem ele, o geral.

| Oportunidade | Fórmula | Premissa padrão | Esforço |
|---|---|---|---|
| 2ª compra para Novos | Novos × conversão × ticket | 8%, janela até 1,5 × C | médio |
| Reativar Em risco | (Em risco − alto valor) × conversão × ticket | 5%, 2 a 3 toques em 30 dias | baixo |
| Resgate pessoal de alto valor Em risco | `high_value_at_risk` × conversão × ticket deles | 15% com contato humano | baixo |
| Reativação única + sunset de Hibernando | Hibernando × conversão × ticket | 2% | baixo |
| VIP para Campeões | Campeões × gasto histórico médio × uplift | 10% | médio |
| Reposição para Fiéis | Fiéis × conversão × ticket | 10%, lembrete em C − 7 dias | médio |
| Boas-vindas para Leads | Leads × conversão × ticket geral | 3% | baixo |
| Cross-sell por afinidade | Σ top 5 pares, nas duas direções: (comprou A e não B) × confiança A→B × captura × preço de B | captura 25% | baixo |
| Carrinho abandonado | (adições − compras) × recuperação × ticket | 10%, só se o SDK vê carrinho | baixo |
| Repor ruptura | Σ venda perdida 30 dias | 30 dias | alto |
| Desovar parados | Σ saldo × preço | caixa, não receita nova | médio |
| Pico sazonal (2 maiores) | receita média do mês × uplift | 5%, planejar em T−45 | médio |
| Objeção mais frequente | sem estimativa | por último | baixo |

Ordene por valor e ajuste, dizendo que ajustou: **margem** informada vira coluna de margem (reativação com 20% de cupom em margem de 35% vale metade); **capacidade** (contato pessoal acima de ~200 clientes vira WhatsApp com template e a conversão cai para 5%); **calendário** (ruptura do herói a 30 dias de data forte sobe ao topo; reativar Hibernando na Black Friday desce); **entregabilidade** (bounce acima de 2% ou reclamação acima de 0,1% põe limpeza e sunset antes de reativação em massa); **rastreio** (sem carrinho no SDK, a linha vira "ativar o SDK de carrinho", sem receita); **histórico** (conversão real de campanha anterior substitui a padrão, com a fonte). Esforço: baixo = uma audiência e uma peça; médio = jornada de 2 a 4 nós ou programa; alto = outro time. Não entra: oportunidade sem dado, receita que já existe (o uplift dos Campeões entra, a compra deles não), número sem premissa.

Parágrafo de cada uma do top 5, em quatro frases: dado com número, premissa, primeiro passo concreto (audiência e filtro, ângulo da peça, janela), onde se executa. Exemplo: "**Reativar Em risco (R$ 48.300).** 1.610 clientes passaram do ciclo (C = 52 dias) sem hibernar; ticket R$ 600. *Premissa: 5% voltam com 2 a 3 toques em 30 dias.* Audiência com última compra entre 78 e 156 dias, email 'o que mudou desde sua última compra' com os produtos de maior lift, frete grátis por 7 dias, sem cupom no 1º toque (`audiencias.md`, `email.md`)."

### 1.13 Modo 3 (leve)

- **Segmentos** pelo RFM nativo (`get_latest_rfm_analysis`: contagens e faixas de última compra, pedidos e valor por segmento, agrupados como em 1.3), sem receita por segmento.
- **Produtos** mais vendidos por receita e unidades (`list_product_recommendation_sales_performance`), cruzados com o estoque.
- **WhatsApp** com receita e ROI atribuídos pela Adstart (`get_business_message_insights`).
- **Amostras** de `preview_audience_customers` (até 20 por página: `ordersAmount`, `ltv`, `ecommerceApprovedLtv`, `rfmCategory`, sem email nem telefone) para ticket e gasto ilustrativos, ditos amostra.
- **Contagens por filtro** do catálogo (`audiencias.md`): comprou em 30/60/90/180/365 dias, nunca comprou, opt-in por canal, engajamento.
- Estoque (saldo ≤ 0, desconhecidos, sem demanda medida), feed (`list_product_feed_items`), jornadas e erros (`get_message_campaign_graph`), bases e sugestões.
- Oportunidades = `total` nativo × ticket do contexto ou da amostra × premissa, marcadas "estimativa leve".
- **Fica de fora**: receita total e recompra calculadas, C observado, coortes, tempo até a 2ª compra, afinidade, sazonalidade, ruptura com demanda, funil. Diga que são o que mais muda um plano de 2ª compra e cross-sell e ofereça o Modo 1 ou 2.
- Números declarados pelo usuário entram marcados "(declarado)"; quando o cálculo vier, liste as divergências ("C declarado 45 dias, observado 71").

### 1.14 Entrega

Na conversa: modo e período; **resumo executivo** em 5 a 8 frases (tamanho, % de recompra, 3 vazamentos, 3 oportunidades com valor: quem lê só isso sabe o que fazer primeiro); tabela de oportunidades; fontes faltantes e o que as destrava (GA4, mapa de categorias, SDK de carrinho); próximo passo (`estrategia.md` ou `audiencias.md`).

Arquivo `dossie-{loja}.md` (2 a 5 páginas): 1 Resumo · 2 Fontes (modo, `requestId`, hora da listagem de campanhas) · 3 Operação (vertical, tipo de operação) · 4 RFM, segmentos, cobertura de canal · 5 Recompra e coortes · 6 Produtos, categorias, afinidade, ciclo por produto · 7 Sazonalidade · 8 Estoque e feed · 9 Funil, campanhas, linha de base · 10 Voz do cliente · 11 Oportunidades · 12 Premissas (C, conversões, categorização, status, fuso) · 13 CDP. Não se guarda entre conversas: quem precisar dele depois reenvia o arquivo.

O dossiê não afirma margem, CAC ou ROI sem dado do usuário, receita por canal sem GA4, nem receita de campanha sem a atribuição de 3.4.

---

## 2. Review de desempenho da operação

O ritual de um líder de performance: de onde veio a variação de receita, qual é o elo mais fraco agora e um plano curto com dono, prazo e valor. Método avançado, texto simples.

### 2.1 Escopo e comparação justa

- **A**: "setembro" = 01 a 30/09; "últimos 30 dias" termina **ontem**; "semana passada" = segunda a domingo; sem pedido, último mês fechado.
- **B**: período anterior com o mesmo número de dias. **YoY** com 13+ meses de pedidos: única comparação que desconta sazonalidade. Semana: também a média das 4 anteriores.
- Comparação justa: mesmo número de dias (senão, receita por dia); fins de semana em cada um (1 a mais vale 3 a 6%); datas do calendário e promoções próprias em A ou B; A terminando há menos de 2 dias (pendentes imaturos; devoluções em até 30 dias); mudança de medição (tag, plataforma, SDK).
- Uma rodada de perguntas, sem travar: margem, meta, mudanças conhecidas (site, preço, verba, estoque), arquivos extras (Search Console, PageSpeed, vendas fora do e-commerce). O que o contexto tem não se pergunta.

### 2.2 Dados por área

Exporte em **três blocos, um `execute` de cada vez** (pedidos, itens e GA4; mídia e navegação; CRM, benchmark, feed e queries). ~30 exportações num `execute` estouram o tempo, e chamadas em paralelo já derrubaram o backend por 10 minutos. Bloco falhou (`BACKEND_UNAVAILABLE`, "Não foi possível validar o acesso"): espere um minuto e repita só ele; o que já tem `requestId` só se checa.

- `ecommerce_orders`, todos os status, de 12 meses antes do início mais antigo até o fim de A ("cliente novo" = sem pedido pago no último ano). Na fila por 5+ minutos: dispare também uma estreita (B até A) e feche com ela, avisando que "novo" é aproximado.
- `ecommerce_order_products` de B (ou YoY) até A.
- `ga4_data` diário de B a A: canais (`date`, `sessionDefaultChannelGroup` · `sessions`, `newUsers`, `transactions`, `totalRevenue`; repetir para YoY); funil (`date` · `sessions`, `itemViewEvents`, `addToCarts`, `checkouts`, `ecommercePurchases`, `totalRevenue`); dispositivo (`date`, `deviceCategory`); orgânico A e B (`landingPagePlusQueryString`, filtro canal Organic Search, `limit: 200`); origens (`date`, `sessionSourceMedium`, `sessionCampaignName` · `sessions`, `transactions`, `totalRevenue`, `advertiserAdCost`, `advertiserAdClicks`; rejeitado, repita sem as duas últimas). Guarde a ordem de dimensões e métricas: `row_json` vem por posição; `date` é AAAAMMDD.
- `meta_ads_data`: `level: "campaign"`, `fields` campaign_id, campaign_name, objective, spend, impressions, clicks, inline_link_clicks, actions, action_values, purchase_roas; `timeRange` B a A; `timeIncrement: "1"`; `action_attribution_windows: ["7d_click","1d_view"]`.
- `google_ads_data`: GAQL com `segments.date`, `campaign.id/name/status/advertising_channel_type`, `metrics.cost_micros/impressions/clicks/conversions/conversions_value` FROM campaign, datas de B a A e `metrics.impressions` maior que 0.
- `navigation_event_metrics` por período (não agrupa por dia): `summary`, `event_type`, `utm_source`, `url`, para A e B.
- `message_campaign_metrics` `campaign_day` de B a A; `benchmark_snapshots` 12 meses; `product_feed_items`; `list_message_campaigns` (sem `deleted`); `list_product_inventory`; `list_knowledge_base_suggestions`.
- Queries que evitam exportação inútil: `list_meta_ad_account_summaries` e `list_google_ad_account_summaries` antes de `meta_ads_data` e `google_ads_data` (lista vazia = sem integração: vá direto ao fallback); `get_business_message_insights` de A e B (WhatsApp); `get_business_utm_config` (ver a escada abaixo); `list_cases` de A e B quando houver atendimento na Adstart (contatos por pedido).

Datas em UTC com `Z`: o dia local 01/09 vai de `2026-09-01T03:00:00.000Z` a `2026-09-02T02:59:59.999Z`.

**Escada de fontes** (tente antes de "não disponível"; fallback nunca aparece como nativo; A e B pela mesma fonte; diga a atribuição: GA4 é último clique não direto e conta o pedido na confirmação, pago ou não):

- Google Ads → GA4 origens `google / cpc` por campanha (custo só com GA4 vinculado) → SDK `utm_source=google`. Perde impressões, CPM, CTR; sem custo, ROAS e CAC.
- Meta Ads → GA4 facebook/instagram/meta com mídia paga → SDK. Perde gasto e tudo que depende dele.
- TikTok, Pinterest, outras (não existem no MCP) → GA4 por origem/mídia; peça o gasto.
- GA4 → navegação do SDK (parcial, sem canal) → só pedidos (árvore Pedidos × Ticket).
- Search Console (não existe) → GA4 orgânico por página de entrada.
- Estoque → disponibilidade do feed → produtos que pararam de vender.
- Motivo de recusa (não existe) → pendentes e cancelados por método; peça ao gateway.
- Métricas de CRM → canal Email do GA4 → SDK `utm_source` email/adstart. Antes de usar o GA4 para o CRM, confira `get_business_utm_config`: `null` ou sem o canal = os links saem sem UTM e a receita do CRM cai como direto; o fallback subestima e isso é um achado de medição, não de desempenho.
- Benchmark → faixas de 2.4. Margem → 40%.

Mídia paga no GA4 = mídia em cpc, ppc, paid, paidsearch, paidsocial, ads, display, cpm, retargeting, remarketing, shopping (ou começando por paid/cpc); origem google, facebook/instagram/meta/fb/ig, tiktok, pinterest, outras. Para cada fallback, uma frase: o que foi usado, o que se perde, o que a conexão traz ("O Meta Ads não está conectado. Usei o GA4: sessões, pedidos e receita do pago de Facebook e Instagram, sem gasto. Para decidir verba, conecte o Meta Ads na Adstart ou me informe o investimento.").

### 2.3 Cálculos

**Pedidos** (data local): aprovado = PAYMENT_APPROVED, INVOICED, DELIVERED; devolvido = RETURNED, PARTIALLY_RETURNED (pago, reportado à parte); cancelado; pendente = PAYMENT_PENDING.
- Receita aprovada (e paga com devolvidos), pedidos, ticket, receita por dia.
- **Aprovação** = pagos ÷ decididos (todos menos pendentes); pendentes nunca entram em taxa. Cancelamento ÷ decididos; devolução ÷ pagos.
- Frete ÷ receita, % com frete zero. Por método (pix, boleto, cartão, débito pelo nome): colocados, decididos, pagos, pendentes, cancelados, aprovação, receita, receita cancelada, parcelas.
- **Cliente novo** = primeiro pedido pago do histórico exportado cai no período; receita de novos vs recorrentes.
- Itens: itens por pedido, preço médio, desconto ÷ preço cheio, share do top 10, 5 produtos que mais subiram e caíram.

**Ruído**: contagens são ruído quando a diferença for menor que 2 × √(A + B) (40 vs 52: limite 19); taxas só mudam com `p_valor` menor que 0,05 **e** 100+ de cada lado; se pedidos são ruído, receita também; abaixo de 5% em base pequena = estável; semana com menos de 100 pedidos compara com a média de 4. Ruído vira "acompanhar", nunca ação.

**Ponte de receita** (log-média; as partes somam a variação): Receita = Sessões × Conversão × Ticket (sem sessões: Pedidos × Ticket). L = (Ra − Rb) ÷ (ln Ra − ln Rb); contribuição = L × ln(fator A ÷ fator B). Mais a ponte aditiva novos vs recorrentes.

**Funil** (GA4; senão SDK): sessão → produto → carrinho → checkout → compra e sessão → compra, A vs B vs YoY; conversão por dispositivo. GA4 difere dos pedidos em 5 a 15%; acima, a tag perde compras.

**Mídia**: Meta com **um só** `action_type` de compra (`omni_purchase`, senão `purchase`, senão `offsite_conversion.fb_pixel_purchase`), cliques = `inline_link_clicks`; Google custo = `cost_micros` ÷ 1.000.000 (camelCase ou snake_case). Por plataforma e somado: gasto, CTR, CPC, CPM, compras, receita atribuída, ROAS, CPA. **MER** = receita aprovada ÷ gasto; **% de mídia**; **CAC de novos** = gasto ÷ novos. **Equilíbrio** do ROAS = 1 ÷ margem (40% = 2,5; saudável 1,5×); campanha abaixo dele com 5%+ do gasto = candidata a corte. Plataformas atribuindo mais que a receita real: decida pelo MER. **ROAS marginal** = Δreceita ÷ Δgasto entre semanas com gasto 10%+ diferente (mediana) e entre A e B por dia. Gasto parcial (fallback sem custo): MER e CAC otimistas; diga.

**Canais**: sessões, conversão e receita por canal; pago (Paid Social, Paid Search, Paid Shopping, Display, Paid Video, Cross-network, Paid Other), orgânico (com % das sessões), Email; páginas orgânicas que mais perderam e ganharam.

**CRM**: jornadas básicas pelo nome das ativas (boas-vindas, carrinho ou `trigger: cart`, pós-compra/rastreio, status de pedido, recompra/reposição, reativação); enviados, entrega, abertura, clique, bounce (÷ enviados), reclamação e descadastro (÷ entregues), alertas com 100+ enviados; receita de CRM = canal Email do GA4, ou sessões do SDK com `utm_source` email/adstart/whatsapp/sms/push. Loja sem o CRM da Adstart: "A loja não tem o CRM da Adstart", sem alertas nem jornadas ausentes.

**Estoque**: produto vendido em B com saldo ≤ 0 (o SKU, ou todos os SKUs do produto); dias em ruptura = dias de A, ou desde `inventoryUpdatedAt` ou da última venda se caírem em A (o menor); **receita perdida** = venda diária em B × dias × preço médio pago; marque o top 20 de B (alerta vermelho). **Cobertura** = saldo ÷ maior venda diária entre A e B; abaixo de 14 dias, liste. Feed: % OUT_OF_STOCK e % inválido.

**Benchmark**: 22 `metric_key`, `dimension_type: sector`, um só setor; `p50_value_mean`, `p75_value_mean`, `p90_value_mean`. Percentis ordenados por "melhor" (p90 menor que p50 = menor é melhor: CAC, custos, % de mídia). Alinhe fração vs percentual em CTR e taxas. Posição: abaixo do p50 / p50 a p75 / p75 a p90 / acima do p90. Valor da loja por chave: `ADSTART_ECOM_AOV` = ticket; `ADSTART_ECOM_GLOBAL_ROAS` = MER; `ADSTART_ECOM_MEDIA_PERCENTAGE` = % de mídia; `CAC_NEW_CUSTOMERS` e `CAC_TOTAL_CUSTOMERS`; `FACEBOOK_*` e `GOOGLE_*` (CPM, CPC, CTR, ROAS, custo por carrinho e compra) da mídia; `GOOGLE_ANALYTICS_*` (conversão, receita por compra, duração) do GA4; `GOOGLE_SEARCH_CONSOLE_CTR` só com arquivo do usuário. Sem email, WhatsApp, frete ou aprovação.

**Ponto de quebra** (série diária de receita, pedidos pagos, aprovação, checkout → compra, sessões, sessões pagas): primeiro dia de A com 3 dias seguidos abaixo de média de B − max(1 desvio, 5% da média), separando dia útil e fim de semana; e primeiro dia em que a média de 7 dias fica 15%+ abaixo da média de B.

**Ranking de restrição**: receita que A recuperaria se cada alavanca voltasse ao melhor patamar (o melhor entre B, YoY e p50 do benchmark), mantendo o resto. Confiança baixa quando a variação é ruído.

| Alavanca | Área | Receita recuperável |
|---|---|---|
| Cada etapa do funil | CRO (checkout → compra: Pagamento) | receita A × (melhor taxa ÷ taxa A − 1) |
| Conversão vs p50 do setor | CRO | receita A × (p50 ÷ conversão A − 1) |
| Sessões pagas, orgânicas, email | Mídia, SEO, CRM | (melhor − sessões A) × conversão do canal × ticket A |
| Aprovação geral; por método com 30+ decididos | Pagamento | receita A × (melhor ÷ aprovação A − 1); por método, receita do método × (B ÷ A − 1) |
| Ticket | Ticket e mix | (melhor − ticket A) × pedidos A |
| Devoluções | Operação | (taxa A − taxa B) × pagos A × ticket A |
| Ruptura | Estoque | Σ receita perdida |
| CPC subiu 5%+ | Mídia | (gasto A ÷ CPC B − gasto A ÷ CPC A) × conversão paga × ticket, limitado à alavanca de sessões pagas |

Cancelamento não entra (espelho da aprovação). Alavancas da mesma área medem a mesma receita: **use a maior de cada área, nunca a soma**.

### 2.4 Limiares

Faixas de bolso, não metas; benchmark com a métrica vence, com a fonte dita.

- **Funil**: sessão → produto 40 a 60% (abaixo: tráfego errado, home, busca); produto → carrinho 8 a 15% (preço, frete na página, foto, ruptura, avaliações); carrinho → checkout 40 a 60% (frete revelado, cupom quebrado, cadastro obrigatório); checkout → pedido 50 a 70% (erro técnico, meios de pagamento, mobile); pedido → pago 75 a 90% (boleto, antifraude, emissor); sessão → pago 0,8 a 2% (reposição 3 a 4%).
- **Pagamento**: Pix pagos 70 a 90% (abaixo de 65%: expirando ou comparando preço); cartão 75 a 90% (abaixo de 70%: antifraude ou emissor; acima de 95% com chargeback: antifraude frouxo); boleto 30 a 50% (cada 10 pontos de boleto no mix tiram 5 a 7 da aprovação; lembrete recupera 5 a 10); mix Pix 35 a 50%, cartão 40 a 55%, boleto 5 a 10% (acima de 15%: Pix com incentivo); 3 a 6 parcelas; cancelados abaixo de 5%; devolvidos 5 a 15% em moda e calçados, 2 a 5% nos demais.
- **Frete**: até 10 a 12% do ticket; 30 a 60% dos pedidos com frete grátis (100% com ticket baixo: pagando demais); limiar de frete grátis ≈ 1,2 × ticket.
- **Mídia**: % de mídia 10 a 20%; MER 5 a 10; Meta CTR de link 1 a 2%, CPM R$ 20 a 60 (30 a 80% mais em novembro), CPC R$ 1 a 3, ROAS 3 a 6, frequência até 3 por semana; Google CTR Search 3 a 6%, Shopping 0,7 a 1,5%, ROAS 4 a 8; top campanha acima de 60% do gasto = risco.
- **Tráfego**: orgânico 20 a 40% (abaixo de 15%: dependência de mídia; queda de 20%+ sem sazonalidade: indexação, migração); direto 10 a 25% (salto: UTM ou tag perdida); email/CRM 15 a 30% da receita (abaixo de 10%: jornadas desligadas); mobile 65 a 80% das sessões com conversão de 50 a 60% da desktop (abaixo de 40%: checkout mobile).
- **Estoque**: top 10 acima de 60% da receita = concentração; feed com 15%+ OUT_OF_STOCK ou 10%+ inválido = anúncios de catálogo perdendo alcance.
- **Verba**: aumentar só com ROAS marginal acima do equilíbrio, conversão estável e sem ruptura nos anunciados, em degraus de 20% por semana; cortar campanha abaixo do equilíbrio por 14 dias com 5%+ do gasto. CRM: limiares de 3.3.

### 2.5 Diagnóstico

- **Uma restrição** (Teoria das Restrições: o elo mais fraco limita tudo). O ranking é hipótese; confirme com três testes: o momento bate no dia a dia (ponto de quebra)? outros sinais concordam (checkout caindo com aprovação de cartão e dúvidas no atendimento)? consertar muda a receita mais que qualquer outra coisa? Falhou em dois, passe à segunda. Nada se destaca: é tráfego qualificado; diga. As outras ficam em "próximas da fila", com valor.
- Sinais: tráfego (sessões caíram, conversão estável, CPM subiu); checkout/pagamento (etapa final caiu, pendentes e cancelados subiram num método); ruptura do herói (top produto sem saldo, página com visita sem carrinho); ticket/mix (pedidos estáveis, ticket caiu); recompra (recorrentes caíram, jornadas ausentes); oferta/preço (conversão caiu em todos os canais sem erro técnico).
- **Ponte em uma frase**, total primeiro: "A receita caiu R$ 118 mil: −R$ 141 mil de visitas pagas, +R$ 31 mil de ticket, −R$ 8 mil de conversão." Ticket maior com menos pedidos costuma ser mix.
- Com YoY, performance é o que sobra depois do calendário; sem, diga o que é efeito de data.
- Verba nova com conversão quebrada é balde furado: a mídia se subordina à restrição. Mídia por fallback sem custo não decide verba.
- Ganho, não só receita: ROAS 3 com margem 30% perde dinheiro; desconto ÷ receita subindo com a receita = receita comprada. Receita subindo só com recorrentes esconde aquisição parada; só com novos a CAC alto é crescimento comprado (LTV ÷ CAC abaixo de 3 pede cuidado; payback acima de 6 meses pede caixa).
- Cada área (mídia, tráfego e SEO, CRO, pagamento, frete, ticket e mix, estoque, CRM e base, atendimento): A vs B, limiar ou benchmark com fonte, uma frase de leitura, número da ação.

### 2.6 Plano de ação

Ordem: **explorar** a restrição (sem gastar, esta semana), **subordinar** (o que para: não aumentar tráfego com checkout quebrado, não promover sem estoque), **elevar** (investimento, 2 a 8 semanas), **ganhos rápidos** baratos fora dela, **quando re-diagnosticar**.

- **Ação 0** (fora da contagem): conectar a integração quando a restrição ou metade da árvore (mídia, GA4) depende de fallback; dono = quem tem acesso à conta.
- Até **10 ações**, ordenadas por bloco, depois impacto ÷ esforço, desempate por confiança. Cada uma: número que justifica (A vs B), dono (mídia, dev/CRO, estoque, financeiro, CRM, atendimento), prazo (nunca passado), impacto em R$ com premissa (ou "não estimado" e por quê), esforço, confiança (alta: causa confirmada; média: provável; baixa: hipótese), como medir em 1 a 2 semanas.
- Gatilhos típicos: checkout → pedido caiu 10+ pontos (reproduzir no celular e desktop, reverter a última mudança); cartão caiu 5+ pontos (motivos ao gateway, retentativa, Pix na recusa); boleto acima de 15% ou pagos abaixo de 40% (lembrete D+1 e D+2, Pix com 3 a 5%); frete acima de 12% do ticket ou carrinho → checkout abaixo de 40% (tabela de frete, limiar em 1,2 × ticket); top 20 sem saldo (repor, substituto, pausar anúncios do SKU, avise-me); CPM subiu 30%+ (criativos onde a frequência passou de 3); desconto subiu 3+ pontos (`calendario-e-ofertas.md`); recorrentes caíram com jornadas ausentes (`estrategia.md`, `jornadas.md`); bounce ou reclamação acima do limiar (pausar, limpar, sunset); sugestões pendentes sobre frete, prazo, troca (`bases-de-conhecimento.md` e a resposta na página). Ação sem gatilho nos dados não entra.
- **O que não fazer agora**: 3 a 5 linhas com número ("Não aumentar a verba de Meta até checkout → pedido voltar a 62% (hoje 48%): cada R$ 1.000 a mais traz R$ 2.100, abaixo do equilíbrio de R$ 2.500").
- **Metas** por nó da árvore com cálculo visível ("R$ 740 mil = 55.000 sessões × 1,45% × R$ 925"). Meta do usuário acima do plano: diga a diferença e o que faltaria.
- **Rituais**: semanal com 8 indicadores que avisam antes (sessões por canal, CPM, CTR, carrinho → checkout, checkout → pedido, aprovação por método, saldo do top 20, bounce) e o limite de cada; re-diagnosticar antes se a restrição voltou ao patamar, a receita por dia mudou 20%+ por 3 dias, houve ruptura no top 10 ou integração nova.
- Mídia, SEO, CRO, pagamento, frete e estoque são executados pela loja ou agência nas plataformas; o MCP não faz nada disso.

### 2.7 Modo 3 (leve)

Sem CSVs não há receita, ponte, funil, mídia nem benchmark: entregue um **review de prontidão** com ruptura atual dos produtos que o usuário diz que vendem (`list_product_inventory`), saúde do feed, jornadas ativas, ausentes e com erro, dúvidas que a IA não respondeu e contagem de compradores do período e do anterior por filtro de compra (`preview_audience_customers`). Números colados do painel (receita, pedidos, sessões, gasto) entram marcados "(informado)" no placar, na ponte e nos limiares. Diga o que o Modo 1 ou 2 acrescenta.

### 2.8 Entrega

Na conversa: modo, períodos, qualidade dos dados em 1 linha; **resumo para o dono** em 5 a 8 frases (o que aconteceu, de onde veio, a restrição e quanto custa, 3 ações, meta); a restrição com a receita recuperável; as 3 ações; o que conectar.

Arquivo `performance-{loja}-{período}.md` (período 2026-09, 2026-W38 ou 2026-Q3; 3 a 6 páginas): 1 Resumo · 2 Período, comparação e qualidade dos dados (tabela de fontes nativa / fallback / indisponível) · 3 Placar (receita aprovada e paga, pedidos, ticket, receita por dia, sessões, conversão, aprovação, gasto, MER, % de mídia, CAC de novos, novos vs recorrentes, cancelados e devolvidos; A, B, variação, YoY, leitura, "(dentro do ruído)") · 4 Ponte · 5 Restrição (três testes, próximas da fila) · 6 Diagnóstico por área · 7 Plano (ação 0, até 10 ações, cartão das 3 primeiras, "O que não fazer agora") · 8 Metas · 9 Rituais · 10 Fontes, premissas, fallbacks e o que conectar.

```
**#N. Verbo + objeto** · bloco: explorar | subordinar | elevar | ganho rápido · dono: ... · prazo: dd/mm
Por quê: número, A vs B. Impacto: R$ ... (premissa). Esforço: ... Confiança: ...
Como medir: indicador, quando olhar, o que esperar.
```

Checklist antes de entregar:
1. Resumo de 5 a 8 frases com o que, por quê, restrição, 3 ações, meta.
2. Termo técnico explicado na primeira vez, inclusive em tabelas e nos "óbvios": sessão (visita), conversão (de cada 100 visitas, quantas viram pedido), ticket médio (valor médio por pedido), funil (caminho da visita ao pagamento), checkout (etapa de pagamento), CRO (converter mais visitas sem comprar tráfego), SEO (aparecer no Google sem pagar), ROAS (quanto voltou para cada R$ 1 de anúncio), MER (venda total ÷ gasto em anúncio), CAC (custo de trazer um cliente novo), CPM/CPC/CTR (preço de mil exibições / do clique / % de quem viu e clicou), aprovação (de cada 100 pedidos fechados, quantos foram pagos), ruptura (sem estoque), restrição (o elo mais fraco), ponte (de onde veio a diferença), ruído (diferença pequena demais para ser real), YoY (vs ano passado), benchmark (lojas do setor; p50 = metade, p75 = as 25% melhores), ponto de equilíbrio (ROAS abaixo do qual a margem não paga a mídia), ROAS marginal (o que o último real trouxe).
3. Cada R$ do resumo reaparece igual no corpo; a receita da restrição é a maior alavanca da área e é a mesma no resumo, na seção 5 e no plano.
4. Nenhum cenário ou prazo com data passada; uma restrição só.
5. Toda ação completa; até 10; "o que não fazer" e metas com número.
6. Todo fallback rotulado e explicado; ação 0 quando cabe.

---

## 3. Review de campanhas de CRM

Ler os números contra a meta, atribuir receita com premissa às claras, fechar A/B com rigor proporcional à amostra e decidir o que manter, ajustar e parar.

### 3.1 Escopo, metas e quando revisar

- Período padrão: 30 dias; uma campanha: do `firstSentAt` até hoje, filtrando exportações por `messageCampaignId`; ritual mensal: compare com os 30 dias anteriores.
- Metas do usuário, da seção 7 do contexto ou da estratégia trazida; sem meta, limiares de 3.3, dito.
- Disparo único: D+3 (entregabilidade, clique) e D+10 (receita, janela de 7 dias fechada). Jornada contínua: semanal nas 4 primeiras semanas, depois mensal (a tendência diária importa mais que a média). A/B: na amostra mínima ou na data limite. Alerta de reputação: no mesmo dia.

### 3.2 Dados

- `list_message_campaigns` com `statuses: ["active","paused","in-edition"]` (sem eles o total já variou de 106 para 3 no mesmo dia); guarde a hora. Métrica sem nome = deletada ou em edição: tente uma chamada só com `["deleted"]`; se rejeitar, mostre o id.
- `get_message_campaign_graph` (até 15 por `execute`; não existe `get_message_campaign`): `flowNodes` com `emailTemplateId`, `booleanDecisionFilter`, `utmConfig`, `recentExecutionErrorGroups` e o nó A/B (`abTestVariantsCount`; null em todos, inspecione as chaves de um nó).
- Queries: `get_message_campaign_flow_node_impact` por campanha (alcance de cada etapa), `get_message_campaign_utm_context` (UTM efetiva de cada nó de email), `get_message_campaign_priority_configuration` (quem perde para quem), `get_business_message_insights` (WhatsApp agregado).
- Exportações: `message_campaign_metrics` (`campaign`, `campaign_day`, `campaign_event_type`), `message_campaign_events`, `ecommerce_orders` aprovados do início do período até o fim + janela (limitado a hoje), `benchmark_snapshots` 12 meses.
- Métricas: contadores `sent/delivered/opened/clicked/bounced/complained/unsubscribed_messages` e `*_rate` em fração; data (`account_timezone_*`) só em `campaign_day`; em `campaign_event_type` as taxas vêm 0.
- Eventos: `type` (`email-sent/-delivered/-opened/-clicked/-bounced/-complained/-unsubscribed` e `whatsapp-sent/-delivered/-read/-reacted`), `full_timestamp` (UTC por premissa), `customer_email`, `email_domain`, `email_message_template_id`, `click_link`, `bounce_type`, `bounce_sub_type`, `origin` (`aws` email, `meta` WhatsApp), `message_campaign_id` (vazio em testes e em boa parte do WhatsApp: meça a proporção).

### 3.3 Métricas, limiares e alertas

Recalcule as taxas pelos contadores (o denominador das prontas não é documentado) e diga. Com menos de 100 enviados, contagens, não taxas. Entrega = entregues ÷ enviados; abertura = abertos ÷ entregues (inflada por proteção de privacidade); clique = clicados ÷ entregues (o mais confiável); CTOR = clicados ÷ abertos; bounce ÷ enviados; reclamação e descadastro ÷ entregues (diga o denominador); RPM = receita atribuída ÷ entregues × 1.000.

| Métrica | Vermelho | Amarelo | Bom |
|---|---|---|---|
| Entrega | abaixo de 97% | 97 a 98,5% | 98,5%+ |
| Bounce | acima de 2% | 1 a 2% | abaixo de 1% |
| Reclamação | acima de 0,1% | 0,05 a 0,1% | abaixo de 0,05% |
| Descadastro | acima de 0,5% | 0,2 a 0,5% | abaixo de 0,2% |
| Abertura promocional / automação | abaixo de 10% / 25% | 10 a 18% / 25 a 40% | 18 a 30% / acima de 40% |
| Clique promocional / automação | abaixo de 0,8% / 2% | 0,8 a 1,5% / 2 a 4% | 1,5 a 3% / acima de 4% |
| CTOR | abaixo de 5% | 5 a 10% | acima de 10% |

Fonte: regras públicas dos provedores (Gmail e Yahoo exigem reclamação abaixo de 0,3% e recomendam 0,1%; Amazon SES revisa a conta com bounce de 5% e reclamação de 0,1% e alerta a partir de 2% e 0,05%) e prática do e-commerce brasileiro. Não é benchmark da Adstart.

**Alertas não negociáveis** (100+ enviados): bounce acima de 2%, reclamação acima de 0,1%, descadastro acima de 0,5%, entrega abaixo de 97%, abertura abaixo de 10% em base própria, ou nenhum clique com 500+ entregues. Custam a entregabilidade de todas as campanhas. Bounce ou reclamação: recomendar **pausar** e limpar (hard bounces fora, inativos há 180+ dias em sunset) antes de voltar. Entrega baixa: domínio, autenticação, bounce por `email_domain`. Descadastro alto: frequência ou promessa quebrada. Abertura baixa com entrega ok: assunto, remetente, horário, A/B. Clique baixo com abertura ok: oferta, CTA, peça (`email.md`).

Complementos: tendência diária (abertura caindo em jornada contínua = fadiga ou lista velha; pico de bounce num dia = importação ruim); bounce por tipo e domínio (hard concentrado = lista comprada ou erro de digitação; soft em massa = reputação); clique por link, decodificando `click_link` (trecho depois de `/L0/` do wrapper `awstrack.me`, sem o sufixo `/1/` + id de rastreio, `urllib.parse.unquote`, sem query string) para ver o CTA que leva o clique e os links mortos; WhatsApp fora das taxas de `message_campaign_metrics`: conte entregues e lidos dos eventos e diga a limitação.

### 3.4 Receita atribuída

Regra padrão (escreva a usada): clique (`email-clicked` com email e campanha; abertura **não** atribui) até **7 dias** antes do pedido aprovado do mesmo email (minúsculo, sem espaços); vários cliques, o **último antes do pedido** leva; cada pedido conta uma vez; receita = Σ `order_total_value` (com frete; diga), pedidos, ticket. Sensibilidade com **3 e 14 dias**: 14 dias acima do dobro de 7 = parte compraria de qualquer jeito. Diga o que ficou fora (pedidos e cliques sem email, marketplace, WhatsApp). Sem grupo de controle, é teto, não lucro.

```python
ev = rd("events.csv"); ped = rd("orders.csv")
cl = ev[(ev.type == "email-clicked") & ev.customer_email.notna() & ev.message_campaign_id.notna()].assign(
    em=lambda d: d.customer_email.str.strip().str.lower(), t=lambda d: utc(d.full_timestamp))[["t", "em", "message_campaign_id"]].sort_values("t")
od = ped[ped.user_email.notna()].assign(em=lambda d: d.user_email.str.strip().str.lower(), t=lambda d: utc(d.order_time)).sort_values("t")
for w in (3, 7, 14):
    m = pd.merge_asof(od, cl, on="t", by="em", direction="backward", tolerance=pd.Timedelta(days=w))
    print(w, m.dropna(subset=["message_campaign_id"]).groupby("message_campaign_id").order_total_value.agg(["count", "sum", "mean"]))
```

Se o CSV de pedidos trouxer `utm_source` preenchido, use como verificação, dizendo que é outra regra.

### 3.5 Testes A/B

Variantes = `email_message_template_id` distintos sob o nó com `abTestVariantsCount` (sem nó, duas campanhas à mesma audiência no mesmo dia, com ressalva). Métrica: a do teste; padrão clique ÷ entregue; objetivo de receita, pedidos atribuídos ÷ entregues. **Vencedor só com `p_valor` menor que 0,05 e amostra mínima por variante** (diferença relativa de 20%, poder de 80%): n = 2 × (1,96 + 0,84)² × p(1 − p) ÷ (0,2p)². Referências: taxa 1% ≈ 39.000; 3% ≈ 12.500; 10% ≈ 3.500; 20% ≈ 1.600; 40% ≈ 600 por variante. Abaixo disso: "sem diferença detectável; continuar até N por variante" e, em jornada contínua, em quantos dias chega lá. Nunca "A teve 12 cliques e B teve 9". Na data limite sem amostra, "sem vencedor" é resultado.

### 3.6 Benchmark

`benchmark_snapshots` **não tem email nem WhatsApp**: serve para ticket (`ADSTART_ECOM_AOV`) e conversão de sessão (`GOOGLE_ANALYTICS_SESSION_CONVERSION_RATE`) contra p50/p75/p90, ordenados por "melhor". Abertura, clique e bounce se comparam com 3.3, com a fonte. Nunca prometa "benchmark de abertura do setor". Linha de base própria (campanhas anteriores, ou de outra ferramenta com ferramenta, período, base e janela) vale mais que qualquer faixa.

### 3.7 Manter, ajustar, parar

- **Parar** hoje: vermelho de bounce ou reclamação; descadastro acima de 0,5% repetido; zero receita com 500+ entregues e clique no vermelho.
- **Ajustar** esta semana: amarelo ou vermelho com causa identificada; clique baixo com abertura ok; vencedor de A/B a aplicar; erro recente no grafo.
- **Manter ou escalar**: verde e meta atingida; RPM acima das demais.
- **Ritmo** (jornada contínua com 4+ semanas): pedidos atribuídos concentrados no último toque, e ainda subindo depois dele, indicam que os primeiros saem cedo demais para o nicho (esperas curtas); último toque com conversão perto de zero e descadastro alto indica que ele chega tarde ou sobra (esperas longas ou um toque a mais). Proponha um A/B de espera (mesma peça, dois tempos) em vez de trocar no escuro, e lembre a regra de tempos (`estrategia.md`, seção 8.1).

Aprendizados vão no arquivo (novas linhas de base, metas revisadas, canal e horário que funcionaram, variante vencedora e próximo teste, cupom que gerou dúvida no atendimento para `bases-de-conhecimento.md`); o usuário decide se atualiza o contexto.

### 3.8 Modo 3 (leve)

Sem CSVs não há taxas de email nem receita atribuída por campanha. Entregue: resultado agregado do WhatsApp (`get_business_message_insights`, regra da Adstart), alcance por etapa (`get_message_campaign_flow_node_impact`), prioridade e UTM, inventário (ativas, pausadas, sem envio, gatilhos), jornadas básicas ausentes, grafos (templates por nó, A/B montado, `recentExecutionErrorGroups`, `publicationBlockers`), tamanho das audiências usadas (`get_audience`) e contagens de engajamento por filtro do catálogo, se houver. Números colados do painel recebem limiares e teste A/B, marcados "(informado)". Atribuição exige Modo 1 ou 2.

### 3.9 Entrega

Na conversa: modo, período, janela, hora da listagem; **3 decisões** (parar hoje, ajustar esta semana, escalar) e receita atribuída total com a premissa em itálico; tabela manter/ajustar/parar (campanha, decisão, número que justifica, próximo passo); o que não deu para medir.

Arquivo `review-{loja}-{período}.md`: 1 Resumo · 2 Por campanha (enviados, entrega, abertura, clique, CTOR, bounce, reclamação, descadastro, pedidos e receita em 7 dias, meta, status ok/atenção/alerta) · 3 Alertas (valor, limiar, causa, ação) · 4 Receita atribuída (regra, 3/7/14 dias, fora da conta, incrementalidade) · 5 A/B (taxas, z, p, mínimo, decisão) · 6 Links e tendência · 7 WhatsApp · 8 Benchmark · 9 Manter, ajustar, parar · 10 Aprendizados · 11 Fontes e premissas (`requestId`, hora da listagem, campanhas sem nome, pedidos sem email, taxas recalculadas).

---

## 4. Agência e grupo de marcas

Cada análise é de uma loja, com os dados dela (`carteira.md`).

- **Agência**: abre com "Preparado por AGÊNCIA para LOJA"; nenhum outro cliente aparece, nem anônimo. No review de campanhas, acrescente "O que fizemos no período" (com datas, consultado na Adstart) e troque "manter/ajustar/parar" por "O que propomos", separando o que depende do cliente.
- **Grupo**: o consolidado lê as entregas de cada marca, sem nova extração; cada marca contra o próprio período e a própria meta; verticais ou tipos de operação diferentes não se ranqueiam por taxa; atribuição nunca cruza marcas.
- **Clientes em comum** entre marcas do grupo: só com "sim" explícito do responsável à pergunta "pode cruzar clientes entre as marcas?"; nunca entre clientes de uma agência. Mesma chave de cliente, só contagens: base de cada marca, compradores em comum por par, fatia sobre a marca menor (abaixo de 10%, 10 a 30%, acima de 30%), quem compra numa e nunca comprou na outra, em quantas marcas cada pessoa compra. Nenhum email ou telefone sai. É piso (um email por marca não é reconhecido). Entra no dossiê como "cross-sell entre marcas: N pessoas", sem R$ até haver conversão medida.
