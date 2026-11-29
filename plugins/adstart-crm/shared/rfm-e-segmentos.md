# RFM e os cinco segmentos

Todas as skills do plugin falam dos clientes usando os mesmos cinco segmentos: **Campeão, Fiel, Novo, Em risco, Hibernando**. Esta é a definição única. `scripts/analyze_store.py` (skill `adstart-business-360`) implementa exatamente o que está aqui; se mudar aqui, mude lá. Lojas que já têm segmentação própria mantêm os nomes e as regras delas: ver "Segmentos do usuário" no fim deste arquivo.

## Por que RFM

Três perguntas respondem quase tudo que o CRM precisa saber sobre um cliente: **quando** comprou pela última vez (Recência), **quantas vezes** comprou (Frequência) e **quanto** gastou (Monetário). Clientes com a mesma combinação se comportam parecido e respondem parecido a uma oferta. O resto (categoria preferida, canal, cidade) refina, mas não substitui.

## Os dados de entrada

Por cliente, a partir dos pedidos **aprovados** (família `PAYMENT_APPROVED`: `PAYMENT_APPROVED`, `INVOICED`, `DELIVERED`; cancelados, devolvidos e pendentes ficam de fora):

- **R**: dias entre a data de referência da análise e o último pedido.
- **F**: número de pedidos distintos.
- **M**: soma de `order_total_value` dos pedidos (inclui frete; se a loja quiser receita líquida, subtraia `order_shipping_value`).

O cliente é identificado pelo email do pedido (minúsculo, sem espaços); sem email, pelo telefone só com dígitos. Um cliente com dois emails vira dois clientes; a CDP da Adstart pode unificar isso melhor, mas o CSV não traz esse vínculo.

## O ciclo de recompra da loja (C)

Quintis fixos ("os 20% mais recentes") quebram em bases pequenas e ignoram que cada loja tem seu ritmo: ração de cachorro se recompra em 30 dias, um sofá em 5 anos. Por isso os cortes de recência são relativos ao **ciclo de recompra próprio**:

> **C** = mediana, em dias, do intervalo entre pedidos consecutivos dos clientes com 2 ou mais pedidos.

Se menos de 30 clientes têm 2+ pedidos, C não é confiável. Use, nesta ordem: o intervalo que o usuário declarar; o padrão do tipo de operação (`tipos-de-operacao.md`: 45 dias para reposição, 90 para sazonal, 180 para durável); sem saber o tipo, **C = 60 dias**. Em qualquer caso é premissa, e o dossiê diz isso. O script usa 60 sozinho; passe `--default-cycle-days <n>` para outro valor. Ele registra `repurchase_cycle_days` e `repurchase_cycle_source` (`"observed"`, `"declared"` quando o valor veio de `--default-cycle-days`, ou `"default"`).

## Scores 1 a 5 (para relatório e para audiências por faixa)

Cada dimensão recebe um score de 1 (pior) a 5 (melhor) por quintil da base: R (menor recência = 5), F (maior frequência = 5), M (maior gasto = 5). Com muitos empates em F (a maioria tem 1 pedido), o score de F usa faixas fixas: 1 pedido = 1, 2 = 2, 3 = 3, 4 a 5 = 4, 6+ = 5. Os scores servem para descrever ("Campeões têm M médio 4,8") e para montar audiências na Adstart por faixa de valor; o segmento em si usa as regras abaixo, não os scores.

## Os cinco segmentos (regras, aplicadas nesta ordem)

| Segmento | Regra | Lê-se como |
|---|---|---|
| **Hibernando** | R > 3 × C | sumiu; qualquer que seja o histórico, o relacionamento esfriou |
| **Em risco** | 1,5 × C < R ≤ 3 × C | passou do ciclo; ainda dá para trazer de volta sem desconto pesado |
| **Campeão** | R ≤ 1,5 × C **e** F ≥ 3 **e** M no top 20% da base | compra sempre, gasta muito, comprou há pouco |
| **Fiel** | R ≤ 1,5 × C **e** F ≥ 2 (e não é Campeão) | voltou pelo menos uma vez e está no ciclo |
| **Novo** | R ≤ 1,5 × C **e** F = 1 | comprou uma vez, recentemente; o trabalho é a 2ª compra |

Observações que importam na prática:

- Um cliente de 1 pedido que passou de 1,5 × C é **Em risco**, não "Novo velho": a janela da 2ª compra está fechando.
- Um Campeão que passa de 1,5 × C vira **Em risco** com flag `was_champion = true` (o script marca `high_value_at_risk`). É o segmento que mais merece atenção humana: pouca gente, muita receita.
- **Hibernando** com F ≥ 3 ou M alto também recebe `high_value`: diferencia o "perdido que valia muito" do comprador único de 2 anos atrás.
- Clientes do CSV `customers` sem nenhum pedido aprovado ficam fora do RFM e aparecem no dossiê como **Leads** (cadastro sem compra), com contagem separada. São audiência de boas-vindas e de 1ª compra, não de recompra.

## Correspondência com as categorias RFM nativas da Adstart

O catálogo de audiências (`get_audience_filter_catalog`, seção `customer`, filtro `rfm`) aceita estas categorias: `champion`, `loyal`, `potentialloyalist`, `new`, `promising`, `needsAttention`, `aboutToSleep`, `cantLooseThem`, `atRisk`, `hibernating`. A regra que a plataforma usa para calculá-las não é exposta pelo MCP, então a correspondência abaixo é **aproximada** e serve para montar audiências a partir do plano; as contagens reais vêm de `preview_audience_customers` com `{ key: "rfm", operator: "and", conditions: [{ operator: "equal", value: "<categoria>" }] }`.

| Segmento do plugin | Categorias nativas que mais se aproximam |
|---|---|
| Campeão | `champion`, `cantLooseThem` (quando ainda recente) |
| Fiel | `loyal`, `potentialloyalist` |
| Novo | `new`, `promising` |
| Em risco | `needsAttention`, `aboutToSleep`, `atRisk`, `cantLooseThem` |
| Hibernando | `hibernating` |

Várias categorias de uma vez (ex.: Em risco = `needsAttention` + `aboutToSleep` + `atRisk`): Regra verificada em 16 out 2026 (retestada): com **até 2 categorias**, tanto um filtro `rfm` com `operator: "or"` e duas conditions quanto um grupo OR com dois filtros `rfm` funcionam; com **3 ou mais categorias, as duas formas derrubam o backend** ("Falha na chamada ao backend"). Portanto: no máximo 2 categorias RFM nativas por audiência; para 3 ou mais, crie audiências separadas (uma por par) ou use o RFM próprio do dossiê (`rfm_per_customer.json`) com filtros de recência/frequência. Um valor fora da lista é aceito em silêncio com `total: 0`.

```json
{ "key": "rfm", "operator": "or", "conditions": [
  { "operator": "equal", "value": "needsAttention" },
  { "operator": "equal", "value": "aboutToSleep" },
  { "operator": "equal", "value": "atRisk" }
] }
```

Na CDP (`source: "custom_object"`, objeto `standard_customer_object`), o mesmo dado se chama `rfm_category_label` e tem **grafia diferente** (camelCase): `champion`, `loyal`, `potentialLoyalist`, `new`, `promising`, `needAttention`, `aboutToSleep`, `cantLoose`, `atRisk`, `hibernating`. Não copie os valores de um filtro para o outro (detalhe em `skills/adstart-audience-builder/references/filtros-audiencia.md`, seção 7).

Quando o dossiê e o preview nativo divergirem muito (por exemplo, 2× mais Hibernando num do que no outro), confie no preview para dimensionar a audiência e no dossiê para a estratégia, e registre a divergência. Numa loja sem pedidos todas as contagens de RFM e de compra voltam 0; só `neverPurchased`, engajamento e CDP contam.

## O que cada segmento quer ouvir

| Segmento | Objetivo do CRM | Mensagem | Frequência de contato |
|---|---|---|---|
| Campeão | manter e transformar em promotor | reconhecimento, acesso antecipado, novidades em primeira mão, pedir avaliação e indicação | alta, mas quase nunca promocional |
| Fiel | aumentar frequência e ticket | cross-sell do que combina com o que já comprou, reposição no ciclo, programa de benefícios | média |
| Novo | garantir a 2ª compra dentro de 1,5 × C | pós-compra impecável, como usar, complemento natural, incentivo pequeno para a 2ª compra | alta nos primeiros 30 dias, depois cai |
| Em risco | trazer de volta antes de hibernar | "sentimos sua falta" com o que mudou, prova social, benefício médio e com prazo | 2 a 3 toques em 30 dias, depois para |
| Hibernando | reativar ou encerrar com dignidade | uma oferta forte e única; se não responder, sunset (reduz envio, preserva entregabilidade) | 1 a 2 toques, depois sunset |

Detalhes de oferta por segmento em `politica-de-oferta.md`.

## Segmentos do usuário (quando a loja já tem os seus)

Quem já roda CRM chega com segmentos próprios ("VIP", "Recorrentes", "Inativos 180+", "Clube") e regras próprias, quase sempre em dias absolutos e não em múltiplos de C. O plugin **não substitui** esses nomes nem essas regras; ele os registra e diz a correspondência. A fonte é a tabela **"Segmentos do usuário"** na seção 4 do dossiê (escrita por `adstart-crm-import`, formato em `skills/adstart-crm-import/references/segmentos-do-usuario.md`): nome do usuário · regra como ele define · tamanho declarado e calculado · como montar na Adstart · segmento do plugin mais próximo.

Regras para todas as skills, quando a tabela existe:

1. **Nome do usuário em tudo** que o usuário lê (estratégia, calendário, briefs, audiências, reviews), com o segmento do plugin entre parênteses na primeira menção de cada arquivo: "VIP (Campeão)", depois só "VIP". Nome de audiência: `<Loja> | <nome do usuário> | <recorte>`.
2. **Política e jornada pelo segmento do plugin correspondente**: a coluna "mais próximo" é o que liga "VIP" à linha de Campeão em `politica-de-oferta.md` (reconhecimento, não desconto) e às jornadas de `adstart-crm-strategy`. Um segmento transversal (clube, B2B, assinante) tem "(nenhum)" nessa coluna e entra como recorte ou supressão, com a política que o usuário declarou.
3. **Audiências pela coluna "Como montar na Adstart"**: `adstart-audience-explorer` dimensiona cada linha com `preview_audience_customers` e `adstart-audience-builder` cria com esse filtro, não com a correspondência aproximada do RFM nativo acima.
4. **O dossiê calculado usa os cortes dele** quando `adstart-crm-workspace/<slug>/segment-rules.json` existe: `analyze_store.py --segment-rules` aceita `recency_unit` (`days` ou `cycles`), `at_risk_after`, `hibernating_after`, `loyal_min_orders`, `champion_min_orders`, `champion_top_share` ou `champion_min_monetary`, e `labels` (nome do usuário por segmento do plugin). As chaves internas continuam as cinco do plugin; o `label` vai ao lado, e `analysis.md` mostra "VIP (Campeão)". Regras por tag, categoria, origem ou campo da CDP não entram no script: ficam na tabela e nas audiências.
5. **Buracos e sobreposições** nas regras do usuário (ex.: nada entre 60 e 90 dias) não são corrigidos por conta própria: `adstart-crm-import` anota em "Observações do plugin" e pergunta; até a resposta, o cliente no buraco segue a regra do plugin e a estratégia diz isso.
6. Se o usuário disser "pode usar os nomes do plugin", a tabela sai do dossiê e a decisão vai para o estado; sem isso, os nomes dele valem em toda sessão.

