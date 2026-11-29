---
name: adstart-audience-explorer
description: 'Dimensiona, sem criar nada, as audiências candidatas de CRM de uma loja da Adstart - traduz os segmentos do dossiê (Campeão, Fiel, Novo, Em risco, Hibernando, Lead) e as audiências padrão de e-commerce (2ª compra, Em risco de alto valor, carrinho abandonado, navegou sem comprar, VIP, sunset, aniversário, cross-sell) em filtros válidos do catálogo (`get_audience_filter_catalog`), mede o tamanho real com `preview_audience_customers`, inclusive o RFM nativo, e entrega `audiencias-{loja}.md` com total, filtros em JSON e supressões prontos para adstart-audience-builder criar. Use sempre que o usuário perguntar "quantos clientes tem em X", "qual o tamanho da audiência de", "quem eu consigo segmentar", "quais audiências montar para a campanha de", quiser conferir a contagem nativa de RFM ou ver os filtros de uma audiência antes de criar, mesmo que não diga "audiência", "preview" nem "MCP". Só leitura - nunca executa create_audience nem outra action; quem cria é adstart-audience-builder.'
---

# Explorador de audiências (adstart-audience-explorer)

O dossiê conta clientes por segmento com um RFM calculado localmente a partir dos pedidos. A plataforma, na hora de criar a audiência, conta de outro jeito: só clientes cadastrados na Adstart, com o RFM nativo dela e com filtros que têm semântica própria ("não comprou nos últimos N dias" não é o mesmo que "recência > N"). Se a estratégia promete "1.610 clientes Em risco" e a audiência criada tem 400, a campanha nasce errada. Esta skill fecha essa distância antes de alguém criar algo: pega cada audiência que a estratégia precisa, escreve o filtro no formato que `preview_audience_customers` aceita, mede o total real e entrega a tabela. O `adstart-audience-builder` só copia os filtros.

Tudo é **leitura**. Nenhuma action (`create_audience`, `update_*`, `delete_*`) roda aqui, mesmo que o usuário peça "já cria": anote como próximo passo e aponte o builder.

## Antes de começar

Leia uma vez por sessão (caminhos relativos a esta pasta):

- `../../shared/rfm-e-segmentos.md`: definição dos segmentos, o ciclo C e a correspondência com as categorias nativas. Se o dossiê tiver a tabela "Segmentos do usuário" (loja com segmentação própria, importada por `adstart-crm-import`), valem os nomes e as regras dela: seção "Segmentos do usuário" desse arquivo. Nesse caso, dimensione cada linha da tabela pela coluna "Como montar na Adstart" e devolva declarado × real.
- `../../shared/politica-de-oferta.md`: supressões obrigatórias e pressão de contato, que viram filtros ou observações.
- `../../shared/mcp-fontes.md`: quirks gerais do MCP.
- `references/filtros-catalogo.md`: os 42 filtros do catálogo, operadores, valores aceitos e o que validou (ou não) no teste.
- `references/audiencias-padrao.md`: filtros exatos das audiências padrão e o código do preview em lote.

## Fluxo

### 1. Business, dossiê e ciclo de recompra

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Use o `businessId` e o `slug` dela.
2. Abra `dossie-<slug>.md` (seções 4, 5 e 11) e `adstart-crm-workspace/<slug>/analysis.json`: `rfm.repurchase_cycle_days` (C), `rfm.segments[]`, `rfm.high_value_at_risk`, `cohorts.recommended_second_purchase_windows` e a tabela de oportunidades, que diz quais audiências a estratégia vai pedir.
3. Converta C em janelas inteiras de dias: Novo = comprou nos últimos 1,5 × C; Em risco = não comprou há 1,5 × C e comprou nos últimos 3 × C; Hibernando = não comprou há 3 × C. Sem dossiê, siga com C = 60 dias, diga que é premissa e recomende rodar `adstart-business-360` depois: a tabela sai igual, só com janelas padrão.

### 2. Catálogo e o que já existe

Uma chamada de `execute` que lê três coisas e devolve só o essencial: `get_audience_filter_catalog` (keys e operadores, para conferir contra a referência: se aparecer uma key nova, use-a e registre), `list_audiences` (id, name, customersCount, filters, aggregationStatus) e `list_customer_tags` (id, label, slug). As audiências existentes evitam duplicar o que a loja já tem e mostram a nomenclatura da casa; as tags só valem no filtro `customerTag` se existirem na lista. Código na seção 1 de `references/audiencias-padrao.md`.

### 3. Montar os candidatos

Além dos candidatos por RFM e comportamento, inclua os **candidatos da CDP** quando a seção 13 do dossiê (ou `cdp-<slug>.md`) mostrar campo com preenchimento > 30%: `source: "custom_object"` com o `customObjectDefinitionId` de `list_custom_object_audience_sources` e filtro `type: "field"` (ex.: `pet.porte equals grande`, `crianca.nascimento_mes_ano` entre datas, `perfil_fitness.treinos_por_semana in [4_5, 6_mais]`). Meça do mesmo jeito; nome `<Loja> | <entidade: recorte> | <canal>`. Objeto que não aparece nas fontes de audiência precisa ser habilitado na interface: vire pendência.

Monte a lista a partir de três fontes: a tabela de oportunidades do dossiê (cada linha tem um alvo), as audiências padrão da referência (adaptadas com C e com as janelas de 2ª compra do dossiê) e o que o usuário pediu. Para cada candidata anote nome sugerido, objetivo, segmento do dossiê, filtros e supressões. Regras que fazem o filtro validar:

- Cada filtro é `{ key, operator: "and" | "or", conditions: [{ operator, value }] }` e `value` é sempre string (`"30"`, `"true"`), mesmo para número e booleano.
- Janela "comprou entre A e B dias atrás" = `purchasedDaysAgo` B **e** `notPurchasedDaysAgo` A, como dois filtros. Faixa numérica (1 pedido exatamente) = um filtro com duas conditions (`gte` e `lte`).
- Várias categorias RFM: no máximo **2 por filtro ou grupo** (filtro `rfm` com `operator: "or"` e 2 conditions, ou grupo OR com 2); com 3 ou mais, as duas formas derrubam o backend (retestado em 16 out 2026). Para contar "Em risco" nativo (3 categorias), some os previews individuais.
- Duas condições que precisam valer **no mesmo pedido** (valor ≥ 300 e nos últimos 6 meses) pedem a relação `orders`; o resto é filtro simples.
- A relação `events` documentada no catálogo é rejeitada pelo validador (ver armadilhas): eventos entram só como filtro simples (`added_to_cart`, `product_viewed`, `view_cart`, `added_payment_info`), sem janela de tempo própria.

### 4. Medir

Uma única chamada de `execute` com todos os previews (`recordsPerPage: 1`, erro capturado por candidata, retorno só com `total` e `error`), mais as 10 categorias nativas e a base inteira (`filters: []`). Cada preview é uma ida ao backend; 25 numa chamada custam o mesmo tempo que uma. Código pronto na seção 2 da referência. Se um filtro voltar "valor inválido", corrija a forma pela referência e rode de novo só aquele; não deixe a linha sumir da tabela.

### 5. Interpretar

- **Base total vs. compradores do dossiê.** Se a plataforma tem muito menos clientes que o CSV de pedidos, os clientes não estão sincronizados (ou vivem na CDP): diga isso, porque nenhuma audiência vai alcançar quem não está lá.
- **RFM nativo vs. dossiê.** Use a correspondência de `rfm-e-segmentos.md`; registre a divergência por segmento. Para dimensionar a audiência vale o preview; para a estratégia vale o dossiê.
- **Tamanho.** Abaixo de 50 clientes, uma audiência promocional não paga o esforço: junte com a vizinha ou alargue a janela. Acima de 40% da base numa única audiência promocional, estreite: a política limita a pressão de contato.
- **Sobreposição.** Duas campanhas na mesma semana para audiências que se cruzam violam o intervalo de 7 dias da política. Meça a interseção com um preview dos filtros combinados (A + B) e proponha a exclusão.
- **Supressões.** "Comprou nos últimos 7 dias" vira `notPurchasedDaysAgo: "7"` dentro do filtro. Descadastro, bounce e reclamação não têm filtro no catálogo: anote como "aplicar na campanha" para o builder e o journey-builder. "Pedido com problema aberto" só sai por `orderPlatformStatus` com o valor bruto da plataforma; sem a lista de status da loja, deixe como pendência.
- **Alcance.** O preview conta clientes, não contatáveis: quem tem email ou telefone é decisão da jornada (`hasCustomerEmail`). Os totais da tabela são tetos.

### 6. Entregar

Salve `audiencias-<slug>.md` na pasta atual: cabeçalho (loja, data, C e origem, total da base na plataforma, tabela do RFM nativo com a divergência), depois a tabela principal com `# · Nome sugerido · Objetivo / segmento · Total (preview) · Filtros (JSON) · Supressões · Observação · Próxima skill`. Nome sugerido no padrão que o `adstart-audience-builder` usa ao criar, `<Loja> | <Segmento ou gatilho> | <recorte>` (ex.: `Casa Verde | Novos | 2ª compra, 1 pedido, 9 a 41 dias`), para que o builder copie sem renomear. Mostre no chat as 5 audiências mais valiosas com total e as pendências (tags inexistentes, status brutos a confirmar, divergências grandes). Próximo passo: `adstart-audience-builder` com este arquivo; se a próxima pergunta for "e os produtos?", `adstart-catalog-intel`.

## Exemplo de linha da tabela

Loja com C = 52 dias (observado), janelas de 2ª compra p25 = 9 e p75 = 41 dias, 1.610 Em risco no dossiê:

| # | Nome sugerido | Objetivo / segmento | Total (preview) | Filtros (JSON) | Supressões | Observação | Próxima skill |
|---|---|---|---|---|---|---|---|
| 3 | Casa Verde \| Em risco \| reativação, 78 a 156 dias | reativar antes de hibernar / Em risco | 1.238 | `[{"key":"notPurchasedDaysAgo","operator":"and","conditions":[{"operator":"equal","value":"78"}]},{"key":"purchasedDaysAgo","operator":"and","conditions":[{"operator":"equal","value":"156"}]}]` | pedido com problema (manual); bounce e reclamação na campanha | dossiê: 1.610 (−23%: clientes sem cadastro na Adstart); RFM nativo atRisk + aboutToSleep + needsAttention = 1.402 | adstart-audience-builder |

A observação carrega a divergência com o número e a causa provável; é ela que impede a estratégia de prometer 1.610 e entregar 1.238.

## Quando parar e perguntar

- O usuário pede uma audiência por um dado que o catálogo não tem (margem, categoria sem integração, consentimento de WhatsApp): diga qual filtro mais se aproxima e qual parte ficará para a campanha ou para a CDP (`list_custom_object_audience_sources`, fora do escopo desta skill).
- Uma tag citada ("VIP") não existe em `list_customer_tags`: pergunte se é para criar a tag (tarefa de outra skill) ou usar a regra por valor.
- A base total na plataforma difere em mais de 50% do dossiê: pare na seção 5 e peça confirmação de que a integração de clientes está ativa antes de dimensionar o resto.

## Armadilhas verificadas (16 out 2026, em conta de teste)

- Toda forma de `{ type: "relation", relation: "events" }` foi rejeitada ("filters: valor inválido"), inclusive o exemplo "Busca por termo" do próprio catálogo. Só os filtros simples de evento validam, e eles não têm janela própria; combine com `notPurchasedDaysAgo` e diga na observação que o evento pode ser antigo.
- A relação `orders` valida, inclusive com uma relação `products` aninhada (`productName`, `platformSkuId`, `quantity`, `paidPrice`). Dentro dela `status` usa o valor normalizado `approved`; o filtro simples `orderPlatformStatus` usa o valor bruto da plataforma ("Entregue").
- Valor inválido em `rfm` (ex.: `"vip"`) é aceito em silêncio e devolve 0. Um total 0 pode ser erro de grafia: confira contra as 10 categorias antes de concluir que a loja não tem ninguém ali.
- `product_viewed` com `contains: ""` casa qualquer cliente com visualização de produto. Serve como "navegou", desde que a observação diga isso.
- A amostra do preview traz `id, fullName, ordersAmount, ltv, ecommerceApprovedLtv, rfmCategory, customerTags` (sem email nem telefone); `rfmCategory` pode vir `null`.
- Limites do contrato: 15 itens por grupo, profundidade 2, uma relação `products` por filtro, janela de data até 3650 dias.
- Conta sem pedidos devolve 0 em tudo, menos `neverPurchased` e os filtros de engajamento. Nesse caso a tabela é um relatório de prontidão.

## Arquivos

- `references/filtros-catalogo.md`: catálogo completo com operadores, valores e status de validação de cada forma.
- `references/audiencias-padrao.md`: audiências padrão com filtros exatos, supressões e o código do preview em lote.
- `evals/evals.json`: prompts de teste da skill.
