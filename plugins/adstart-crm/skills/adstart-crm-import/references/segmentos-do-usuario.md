# Segmentos do usuário

Lojas que já fazem CRM têm segmentos com nome próprio ("VIP", "Inativos 90+", "Recorrentes", "Clube") e regras próprias (dias desde a última compra em valor absoluto, nº de pedidos, gasto, tag, categoria comprada, origem). O plugin não substitui esses nomes: ele os registra, diz como reproduzi-los na Adstart e qual dos seus cinco segmentos é o mais próximo, para que a política de oferta e as jornadas padrão continuem fazendo sentido. A definição única dos cinco segmentos do plugin está em `../../../shared/rfm-e-segmentos.md`; a seção "Segmentos do usuário" dali diz como as outras skills tratam esta tabela.

## 1. A tabela do dossiê (seção 4)

Uma linha por segmento do usuário, nesta forma:

| Segmento (nome do usuário) | Regra, como o usuário define | Tamanho declarado | Como montar na Adstart | Segmento do plugin mais próximo |
|---|---|---|---|---|
| VIP | 3+ pedidos nos últimos 12 meses e gasto ≥ R$ 1.500 | ~800 | pedidos: `count ≥ 3` em 365 dias + `sum(order_total_value) ≥ 1500` (relação `orders`) | Campeão |
| Recorrentes | 2+ pedidos, último há menos de 90 dias | ~2.400 | `orders.count ≥ 2` e última compra ≤ 90 dias | Fiel |
| Novos | 1 pedido nos últimos 60 dias | ~1.100 | `orders.count = 1` e última compra ≤ 60 dias | Novo |
| Esfriando | última compra entre 90 e 180 dias | ~3.000 | última compra entre 90 e 180 dias | Em risco |
| Inativos 180+ | última compra há mais de 180 dias | ~9.500 | última compra > 180 dias | Hibernando |
| Clube | tag `clube` na plataforma | ~600 | tag de cliente (`list_customer_tags`) ou campo da CDP | (nenhum; é um recorte transversal) |

Regras:

- **Nome e regra são copiados como o usuário escreveu**; a coluna "Como montar na Adstart" é a tradução para o catálogo de filtros (`get_audience_filter_catalog`), que `adstart-audience-explorer` confere e dimensiona e `adstart-audience-builder` cria. Se a regra não tiver tradução (ex.: "quem respondeu a pesquisa"), escreva "sem equivalente no catálogo; precisa de tag ou campo da CDP" e deixe como pendência.
- **Sobreposição e buraco**: se as regras do usuário deixam clientes sem segmento (ex.: nada entre 60 e 90 dias) ou em dois ao mesmo tempo, não corrija; anote em "Observações do plugin" de `importacao-<slug>.md` com o tamanho aproximado do buraco, e pergunte na lista de confirmações.
- **Segmento transversal** (clube, atacado, B2B, assinante): não substitui um segmento de ciclo; entra com "(nenhum)" na última coluna e é usado como recorte ou supressão nas audiências.
- **Tamanho declarado** é o que o usuário disse, com "~"; o tamanho real na Adstart vem do explorer. Quando o dossiê calculado rodar, a tabela ganha a coluna "Tamanho calculado".

## 2. `segment-rules.json` para o script do dossiê

Quando as regras do usuário são de recência, frequência e gasto (RFM), `adstart-business-360` pode calcular o dossiê **com os cortes dele** em vez dos do plugin: salve `adstart-crm-workspace/<slug>/segment-rules.json` e a skill passa `--segment-rules` ao `analyze_store.py`. Campos (todos opcionais; o que faltar usa o padrão do plugin):

```json
{
  "recency_unit": "days",
  "at_risk_after": 90,
  "hibernating_after": 180,
  "loyal_min_orders": 2,
  "champion_min_orders": 3,
  "champion_top_share": 0.2,
  "champion_min_monetary": 1500,
  "labels": {
    "Campeão": "VIP",
    "Fiel": "Recorrentes",
    "Novo": "Novos",
    "Em risco": "Esfriando",
    "Hibernando": "Inativos 180+"
  },
  "source": "planilha segmentos-2026.xlsx, importada em 10/11/2026"
}
```

- `recency_unit`: `"days"` (cortes em dias absolutos, como a maioria das lojas define) ou `"cycles"` (múltiplos do ciclo de recompra C, como o plugin: 1,5 e 3).
- `at_risk_after` e `hibernating_after`: a partir de quantos dias (ou ciclos) o cliente deixa de estar "no ciclo" e, depois, "some".
- `champion_min_orders`, `champion_top_share`, `champion_min_monetary`: Campeão exige os pedidos mínimos **e** (gasto no top X% da base **ou** gasto mínimo absoluto, o que o usuário tiver definido; com os dois, vale o absoluto).
- `loyal_min_orders`: Fiel a partir de quantos pedidos.
- `labels`: o nome do usuário para cada segmento do plugin. O script mantém as chaves internas e grava `label` ao lado; o `analysis.md` e o dossiê mostram "VIP (Campeão)" na primeira menção e "VIP" nas seguintes.

O que o script **não** reproduz: regras por tag, categoria, origem ou campo da CDP (ficam só na tabela e nas audiências da Adstart) e segmentos que não sejam de ciclo (clube, B2B). Para esses, o dossiê calcula os cinco do plugin e a tabela diz a correspondência.

## 3. Como as outras skills usam a tabela

- `adstart-crm-strategy`, `adstart-campaign-calendar`, `adstart-offer-policy`: escrevem com o nome do usuário, com o segmento do plugin entre parênteses na primeira menção de cada arquivo ("VIP (Campeão)"), e aplicam a política de oferta do segmento do plugin correspondente (um VIP recebe reconhecimento, não desconto). Segmento transversal recebe a política que o usuário declarou ou a do segmento de ciclo de cada cliente.
- `adstart-audience-explorer` e `adstart-audience-builder`: usam a coluna "Como montar na Adstart" como filtro e o nome do usuário no padrão `<Loja> | <Segmento> | <recorte>` (ex.: `Casa Verde | Inativos 180+ | com email`).
- `adstart-campaign-review`, `adstart-performance-review`: reportam por nome do usuário.
- Skills de peça: não falam de segmento com o cliente final; usam o brief.

Se o usuário disser "pode usar os nomes do plugin", apague a tabela e registre a decisão no estado; sem isso, os nomes dele valem.
