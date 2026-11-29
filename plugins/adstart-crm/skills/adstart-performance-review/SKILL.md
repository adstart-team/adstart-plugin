---
name: adstart-performance-review
description: 'Faz o review de performance da operação inteira de uma loja da Adstart, no fechamento da semana, do mês ou do trimestre - lê pelo MCP os pedidos, a mídia paga (meta_ads_data, google_ads_data), o tráfego e o funil (ga4_data), estoque, campanhas de CRM e o benchmark do setor, compara o período com o anterior e com o ano anterior, monta a árvore e a ponte de receita, encontra a restrição e entrega `performance-{loja}-{período}.md` com placar, diagnóstico por área, plano de ação com dono, prazo e impacto em R$ e metas do próximo período, em linguagem simples. Use sempre que o usuário perguntar como foi o mês, a semana ou o trimestre, por que a receita, a conversão, o ROAS, o ticket ou o tráfego caiu ou subiu, o que fazer para vender mais, onde está o gargalo, ou pedir análise de performance, relatório de resultados ou plano de ação, mesmo que não diga "performance" nem "MCP". Para uma campanha específica a skill é adstart-campaign-review; para base de clientes e RFM, adstart-business-360. Só leitura.'
---

# Review de performance da operação (adstart-performance-review)

Um Líder de Performance de um e-commerce grande faz, toda semana e todo mês, o mesmo ritual: senta com os números da operação inteira, descobre **de onde veio** a variação de receita, aponta **o elo mais fraco da corrente** naquele momento e sai com um plano curto, com dono, prazo e valor esperado. Esta skill entrega esse ritual para quem não é especialista: os conceitos avançados (árvore de receita, ponte de receita, Teoria das Restrições, ROAS marginal, ruído estatístico) ficam no método; o texto que o usuário lê é simples, com cada termo explicado na primeira vez em que aparece.

O resultado é `performance-<slug>-<periodo>.md` na pasta atual (ex.: `performance-casa-verde-2026-09.md`), mais os dados e o `performance.json` em `adstart-crm-workspace/<slug>/performance-<periodo>/`.

Tudo é **leitura**. Nenhuma action do MCP (`create_*`, `update_*`, `delete_*`) é executada aqui, mesmo que o usuário peça "já pausa a campanha" ou "já cria a audiência": a ação entra no plano com a skill ou o time que executa.

## Antes de começar

Leia uma vez por sessão (caminhos relativos a esta pasta):

- `../../shared/mcp-fontes.md`: exportações assíncronas, datas UTC com `Z`, quirks de cada capability.
- `references/conceitos.md`: o método (árvore e ponte de receita, Teoria das Restrições em 5 passos, ROAS médio vs marginal, MER, ruído, comparação justa), com a explicação simples que o relatório deve repetir.
- `references/fontes-por-area.md`: que dado do MCP responde cada área (mídia, tráfego e SEO, CRO, pagamento, frete, estoque, CRM) e o que não existe.
- `references/fallbacks.md`: a escada de fontes (nativa → fallback → indisponível) e as frases para dizer ao usuário o que foi usado no lugar e o que a conexão nativa traz. Leia sempre que uma fonte faltar.

Na hora de extrair, abra `references/extracao-mcp.md`; na hora de interpretar, `references/limiares.md`; na hora de escrever, `references/plano-de-acao.md` e `references/template-relatorio.md`.

## Fluxo

### 1. Escopo: business, período, comparação e perguntas

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Não presuma a loja. Use o `businessId` e o `slug` dela.
2. **Período analisado (A)**: o que o usuário pediu. "Setembro" é 01/09 a 30/09; "últimos 30 dias" termina **ontem** (hoje está incompleto); "semana passada" é segunda a domingo; "Q3" é jul a set. Sem pedido, use o último mês fechado.
3. **Comparação (B)**: por padrão, o período imediatamente anterior com o **mesmo número de dias** (mês vs mês anterior, semana vs semana anterior). Quando houver 13 meses ou mais de pedidos, adicione o **mesmo período do ano anterior (YoY)**, porque é a única comparação que não confunde sazonalidade com performance. Para semana, adicione a média das 4 semanas anteriores. Se o usuário pediu outra comparação, use a dele.
4. **Comparação justa** (anote no relatório): mesmo número de dias e composição parecida de dias da semana; datas promocionais em A ou em B (cruze com `../../shared/calendario-varejo-br.md` e com `firstSentAt` das campanhas); **maturidade** dos dados (pedidos dos últimos 2 dias ainda podem estar `PAYMENT_PENDING`; devoluções levam até 30 dias para aparecer); período parcial.
5. Faça **uma única rodada de perguntas**, sem travar o trabalho: margem bruta média (%), meta de receita do período, custo fixo mensal (se quiser lucro), mudanças que ele já sabe (site, preço, verba, estoque, time), datas promocionais próprias, arquivos extras que ele tenha (Search Console, PageSpeed, vendas de loja física ou ERP). Siga com as premissas padrão de `references/limiares.md` se ele não responder, e deixe isso escrito.
6. Reaproveite o que já existe na pasta: `dossie-<slug>.md` (base, RFM, recompra: não refaça), `review-<slug>-*.md` (detalhe de CRM), `estrategia-<slug>.md` (metas). Crie `adstart-crm-workspace/<slug>/performance-<periodo>/data/`.
7. **Dados já exportados** (o usuário aponta uma pasta com os CSVs e JSONs do contrato de `references/extracao-mcp.md`): pule a extração, copie ou aponte a pasta como `data/`, confira o `manifest.json` (períodos, bloco `ga4`) e registre na seção de fontes que os dados vieram prontos, com a data da exportação. O resto do fluxo é igual.

### 2. Extrair (três chamadas de `execute`, uma de cada vez, e um download)

Código pronto em `references/extracao-mcp.md`. As exportações cobrem A, B e YoY de uma vez (pedidos e itens com todos os status, GA4 por canal, funil, dispositivo e origem/mídia com granularidade diária, Meta e Google Ads diários por campanha, navegação por período, métricas de campanha por dia, benchmark dos últimos 12 meses) e vão em **três blocos sequenciais**: pedidos, itens e GA4; mídia e navegação; CRM, benchmark, feed e queries leves (estoque paginado, campanhas com `statuses` explícitos, sugestões das bases de conhecimento). Uma chamada só com tudo estoura o tempo do MCP, e chamadas em paralelo derrubaram o backend da Adstart (22 out 2026): uma de cada vez, sempre. No fim, monte `manifest.json` com os `requestId` e o bloco fixo de dimensões e métricas do GA4 (o CSV do GA4 não traz cabeçalho por nome).

Depois, `check_resource` de cada `requestId`, a cada 30 a 60 segundos, até não haver `queued`/`processing` (**não dispare de novo**). Se a exportação longa de pedidos passar de 5 minutos na fila, dispare também uma estreita (de B até A) e feche o review com ela; "cliente novo" fica como aproximação e o script avisa. Baixe tudo em até 10 minutos:

```bash
python3 scripts/download_exports.py adstart-crm-workspace/<slug>/performance-<periodo>/data orders="<url>" order_items="<url>" ga4_channels="<url>" ...
```

Se o `execute` estourar o tempo ou o backend devolver `BACKEND_UNAVAILABLE` / "Não foi possível validar o acesso", espere um minuto e repita **só o bloco que falhou**; exportações que já devolveram `requestId` não são disparadas de novo, só checadas.

Registre a tabela de fontes **antes** de analisar: `ok`, `vazio` ou `falhou: <errorMessage>`. Mídia e GA4 falham com `No Meta Ads/Google Ads/GA4 credentials found` quando a loja não conectou a integração; isso não trava o review (pedidos, navegação, estoque e CRM seguem), mas vira o primeiro item de "o que destravar" porque sem mídia e GA4 metade da árvore de receita fica cega.

**Escada de fontes.** Fonte nativa faltou? Antes de escrever "não disponível", use o fallback de `references/fallbacks.md`: Google Ads, Meta, TikTok ou Pinterest sem integração entram pelo GA4 por origem/mídia e campanha (`ga4_sources`: sessões, pedidos, receita e, quando o GA4 está vinculado ao Google Ads, custo); GA4 ausente entra pela navegação do SDK; Search Console não existe e entra pelo GA4 orgânico; estoque ausente entra pela disponibilidade do feed. O script já faz isso com os arquivos que encontrar e lista cada fallback na seção "Fontes usadas por fallback e o que conectar". O que não muda: o relatório diz, para cada fallback, **o que foi usado no lugar, o que se perde e o que a conexão nativa traz**, e nunca apresenta número de fallback como se fosse nativo.

### 3. Calcular

```bash
python3 scripts/analyze_performance.py adstart-crm-workspace/<slug>/performance-<periodo>/data \
  --period 2026-09-01 2026-09-30 --compare 2026-08-01 2026-08-31 [--yoy 2025-09-01 2025-09-30] \
  [--margin 0.45] [--tz-offset -3] [--sector informatica]
```

Gera `performance.json` (tudo) e `performance.md` (tabelas prontas) na pasta `performance-<periodo>/`. O script calcula: placar A vs B (e YoY, inclusive automático quando o histórico de pedidos cobre o ano anterior) com sinal de **ruído** e variação por dia quando os períodos têm tamanhos diferentes; ponte de receita; funil por etapa com a receita recuperável de cada uma; ponto de quebra (o dia em que cada métrica mudou de patamar) e última venda dos produtos em ruptura; aprovação de pagamento por método; frete; mix de origem, marketplace e estado; produtos que subiram e caíram; ruptura com demanda e receita perdida estimada; mídia por plataforma e campanha (gasto, receita, ROAS, CPA, CAC) e o MER (receita total ÷ gasto total); canais do GA4 e SEO (orgânico); dispositivos; CRM; posição no benchmark; cobertura de estoque em dias; e o **ranking de restrição** (quanto a receita recupera se cada alavanca voltar ao melhor patamar conhecido), com a maior alavanca por área, porque alavancas da mesma área medem a mesma receita por ângulos diferentes e não se somam. Leia `performance.md` inteiro antes de escrever uma linha.

Confira à mão os três números que mais pesam (receita A, receita B, gasto de mídia) contra os CSVs: um `status` fora da família aprovada ou um valor em centavos muda a conclusão inteira. Se o formato de `result_json` (Meta, Google) ou `row_json` (GA4) não for reconhecido, o script diz e mostra a primeira linha: ajuste o `manifest.json` ou converta o arquivo e rode de novo em vez de calcular à mão.

### 4. Diagnosticar como um líder de performance

O script é determinístico; o julgamento é seu, e é ele que separa um relatório útil de uma tabela.

- **Passo 1 da Teoria das Restrições: nomear a restrição.** O ranking do script é uma hipótese. Confirme com três testes: o momento bate (a queda da etapa coincide com a queda da receita, no dia a dia)? outros sinais concordam (um checkout que caiu junto com a aprovação de cartão e com reclamações no atendimento é mais crível do que um número isolado)? consertar isso muda a receita mais do que qualquer outra coisa? Uma restrição por vez; as outras ficam como "próximas da fila". Se nada se destaca, a restrição é a de sempre no e-commerce brasileiro: tráfego qualificado; diga isso.
- **Fallbacks**: toda área que entrou por fallback aparece no diagnóstico com a frase pronta de `references/fallbacks.md` (o que foi usado, o que se perde, o que a conexão traz). Mídia pelo GA4 sem custo não decide verba: peça o gasto ao usuário ou condicione a decisão à conexão.
- **Receita recuperável da restrição**: use a **maior** alavanca da área, nunca a soma. "Checkout → compra" e "aprovação de cartão" medem a mesma receita perdida por ângulos diferentes; somá-las infla o número e o dono vai cobrar o total depois. Se quiser mostrar as duas, diga que se sobrepõem.
- **Pendentes recentes**: pedidos `PAYMENT_PENDING` dos últimos 2 dias não entram em nenhuma taxa de aprovação, nem na da última semana; o script já os exclui, e o cálculo à mão precisa fazer o mesmo.
- **Ponte de receita**: diga em uma frase de onde veio a variação ("a receita caiu R$ 118 mil: −R$ 141 mil por menos sessões pagas, +R$ 31 mil por ticket, −R$ 8 mil por conversão"). Quem lê precisa entender sem olhar a tabela.
- **Sinal vs ruído**: variação marcada como ruído pelo script não vira conclusão nem ação. Com 40 pedidos, ±13 é acaso.
- **Sazonalidade vs performance**: se YoY existe, performance é o que sobra depois de descontar o calendário. Sem YoY, cruze com o calendário varejista e diga o que é efeito de data.
- **Mídia**: ROAS que a plataforma reporta é a versão dela; o MER (receita total ÷ gasto total) é a verdade da loja. Só recomende aumentar verba quando o ROAS **marginal** (o que o último real trouxe, visível na comparação entre semanas ou campanhas) está acima do ponto de equilíbrio dado pela margem informada. Aumentar verba com conversão quebrada é encher balde furado: subordine a mídia à restrição.
- **Cada área** (mídia, tráfego e SEO, CRO, pagamento, frete, ticket e mix, produtos e estoque, CRM e base, atendimento): números A vs B, benchmark ou limiar de `references/limiares.md`, uma frase de leitura ("o que isso significa") e o que fazer. Área sem dado não some: "Não disponível: motivo" e o que conectar.
- **Base pequena ou sem dados** (feed de 1 item, pedidos zerados, poucas dezenas de sessões): o review vira um **relatório de prontidão** (o que está conectado, o que falta, o que o primeiro review real vai mostrar). Diga isso no resumo, sem inventar análise.

### 5. Plano de ação

Siga `references/plano-de-acao.md`. O plano nasce dos 5 passos da Teoria das Restrições aplicados à restrição nomeada: **explorar** (tirar o máximo dela sem gastar, esta semana), **subordinar** (o que o resto da operação para de fazer para não desperdiçar a restrição), **elevar** (o que exige investimento) e **voltar ao passo 1** (quando re-diagnosticar). Depois entram ganhos rápidos fora da restrição, só se forem baratos. Regras:

- Quando a restrição, ou metade da árvore de receita (mídia, GA4), entrou por fallback ou ficou indisponível, a **ação 0** do plano é conectar a integração na Adstart (ou enviar o arquivo), com o dono que tem acesso à conta e o que ela destrava no próximo review. Ela não conta entre as 10.
- No máximo 10 ações, as 3 primeiras destacadas. Cada ação carrega **o número que a justifica**, dono sugerido (mídia, dev/CRO, estoque, financeiro/pagamentos, CRM, atendimento), prazo, impacto em R$ com a premissa ao lado, esforço e confiança, e **como medir** em 1 ou 2 semanas.
- Uma seção **"O que não fazer agora"** com a mesma força das ações: é ela que evita o erro mais comum (gastar na alavanca errada).
- **Metas do próximo período** por nó da árvore de receita, derivadas das ações, com o cálculo visível.
- Para ações de CRM aponte a skill que executa (`adstart-crm-strategy`, `adstart-journey-builder`, `adstart-audience-builder`, `adstart-knowledge-base-curator`); para mídia, CRO, pagamento e estoque aponte o time ou a plataforma, porque o MCP não executa nada disso.

### 6. Escrever e entregar

Siga `references/template-relatorio.md` seção por seção, copiando as tabelas de `performance.md` e escrevendo a leitura por cima. O **resumo para o dono** (seção 1) tem 5 a 8 frases e precisa bastar: o que aconteceu, por quê, qual é a restrição, as 3 ações e a meta. Linguagem: frases curtas, português do Brasil, termo técnico sempre com a explicação entre parênteses na primeira vez, R$ com separador de milhar, percentuais com 1 casa, número sem origem não entra, estimativa sem premissa não entra.

O mesmo número tem o mesmo valor no relatório inteiro: se uma ação usa uma premissa diferente da seção de diagnóstico, diga qual e por quê. Um cenário que já passou ("se corrigir até o dia 15") não entra no resumo quando o relatório é escrito depois dessa data.

Antes de entregar, rode o checklist automático e corrija cada aviso:

```bash
python3 scripts/check_report.py performance-<slug>-<periodo>.md
```

Ele conta as frases do resumo (alvo 5 a 8), acha termos técnicos usados sem explicação na primeira vez, confere se cada valor em R$ do resumo reaparece no corpo, e se o plano tem até 10 ações com dono, prazo e impacto preenchidos. É o que o leitor não especialista vai sentir primeiro; relatório que não passa ainda não está pronto.

Salve `performance-<slug>-<periodo>.md` na pasta atual. No chat mostre o resumo, a restrição com a receita recuperável e as 3 ações; diga onde está o relatório, o que não deu para medir e o que o usuário precisa conectar ou informar para o próximo review ser mais completo.

## Armadilhas conhecidas (verificadas em 22 out 2026, em conta de teste)

- `meta_ads_data`, `google_ads_data` e `ga4_data` devolvem `status: "failed"` com `errorMessage` `[ai-agent] No Meta Ads/Google Ads/GA4 credentials found for this business` quando a integração não existe. Não é erro de código: registre e siga.
- `benchmark_snapshots` devolve 22 `metric_key` (lista em `references/fontes-por-area.md`), todos com `dimension_type: sector` e **um só `dimension_value`** (o setor da loja, por exemplo `informatica`). Os percentis são ordenados por "melhor": em CAC e em `ADSTART_ECOM_MEDIA_PERCENTAGE`, p90 < p50. Não há benchmark de email, WhatsApp, frete ou aprovação de pagamento.
- `navigation_event_metrics` não agrupa por dia: uma exportação **por período** (sufixos `_A`, `_B`). Cobre só o que o SDK da Adstart viu; não é o tráfego total da loja. Poucas sessões e nenhum evento de carrinho ou compra indicam SDK fora da loja ou incompleto.
- `ecommerce_orders`: `PAYMENT_PENDING` nos últimos dias é imaturidade, não problema; `CANCELED` sem `PAYMENT_APPROVED` antes costuma ser boleto não pago ou cartão recusado. Nulos vêm como `\N`. `order_time` é UTC; o script converte para Brasília.
- Formato de `result_json` (Meta, Google) e `row_json` (GA4) **não verificado** (o teste foi feito sem credenciais de mídia): o script aceita as formas mais prováveis e avisa quando não reconhece.
- Não existe no MCP: dados de Search Console (só o benchmark `GOOGLE_SEARCH_CONSOLE_CTR`), velocidade de página, custo de produto ou margem, motivo de recusa de pagamento, conversas de atendimento. Peça ao usuário ou marque como indisponível.
- `list_message_campaigns` sem `statuses` é inconsistente: passe `["active","paused","in-edition"]` sempre. Em 22 out 2026 o backend **rejeitou** `"deleted"` dentro de `statuses`; não inclua.
- O backend da Adstart ficou indisponível por 10 minutos em 22 out 2026 (`BACKEND_UNAVAILABLE`, "Não foi possível validar o acesso") depois de quatro `execute` em paralelo, e um `execute` com ~30 exportações estourou o tempo: três blocos, um de cada vez. A exportação de pedidos de 25 meses ficou `queued` por mais de 13 minutos no teste: use a estreita como fallback.
- `get_knowledge_base_quality.pendingCount` veio 0 com 2 sugestões em `list_knowledge_base_suggestions`: conte pela lista. `check_resource.metadata` costuma vir vazio (sem `rowCount`).

## Arquivos

- `scripts/analyze_performance.py`: toda a análise (placar, ponte, funil, pagamento, frete, mix, produtos, estoque, mídia, canais, CRM, benchmark, ranking de restrição). Só biblioteca padrão.
- `scripts/make_fixture.py`: gera uma loja sintética com problemas plantados, para testar o script e a skill.
- `scripts/test_analyze_performance.py`: testes (`python3 -I scripts/test_analyze_performance.py`).
- `scripts/download_exports.py`: baixa as exportações pelas URLs assinadas.
- `scripts/check_report.py`: checklist do relatório (frases do resumo, termos sem explicação, números do resumo vs corpo, plano completo).
- `references/conceitos.md`: o método e a linguagem simples de cada conceito.
- `references/fontes-por-area.md`: fonte do MCP por área, os 22 `metric_key` do benchmark, o que não existe.
- `references/fallbacks.md`: escada de fontes por área, frases para o relatório, como o script classifica origem/mídia do GA4.
- `references/extracao-mcp.md`: código das duas chamadas, nomes de arquivo que o script espera, `manifest.json`.
- `references/limiares.md`: taxas de referência, premissas padrão, regras de ruído e de comparação justa.
- `references/plano-de-acao.md`: como transformar diagnóstico em ações, pontuação, metas, rituais.
- `references/template-relatorio.md`: o template de `performance-<slug>-<periodo>.md`.
- `evals/`: casos de teste.
