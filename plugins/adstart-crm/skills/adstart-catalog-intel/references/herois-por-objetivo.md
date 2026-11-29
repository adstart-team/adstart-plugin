# Produtos-herói: regras por objetivo e por segmento

"Herói" é o produto que a peça mostra em destaque porque tem a maior chance de fazer **aquele** cliente agir **naquele** momento. Não é o mais bonito nem o que o gerente quer vender: é o que os dados dizem. Cada bloco tem até 4 produtos, porque acima disso a peça vira catálogo e o clique se dilui. A ordem dentro do bloco importa: o primeiro é o que aparece no topo do email e na única imagem do WhatsApp.

## Pré-requisitos de qualquer herói

Todos valem ao mesmo tempo; um produto que falha em qualquer um sai do bloco, por melhor que seja o número:

1. **Real**: passou no teste de usabilidade (sem placeholder, link da loja, preço > 0).
2. **Em estoque**: saldo > 0 em pelo menos uma variação ativa; se o estoque é desconhecido, `availability = IN_STOCK` no feed e a observação "estoque não verificado".
3. **Não está em ruptura com demanda** (`inventory.stockout_with_demand`): mesmo que o feed diga IN_STOCK, o saldo da integração manda.
4. **Pode entrar na peça**: fora da lista de restrições do usuário (licenciados, kits sob encomenda).
5. **Preço coerente**: se `salePrice` existe, é menor que `price`; preço do feed dentro de ±30% do `avg_price` do dossiê (fora disso, o feed está desatualizado: avise).

## Por objetivo

| Objetivo | Quem recebe | Ranking | Fonte | Observação |
|---|---|---|---|---|
| **Entrada** | Leads, boas-vindas, aquisição | `entry_products` por `first_orders`; desempate por `top_products_by_orders` | dossiê seção 6 | produto de ticket acessível que já provou converter o primeiro pedido; evite o mais caro |
| **Recompra** | Novos (2ª compra), Fiéis (reposição) | `repurchase_products` por `repeat_orders`; consumíveis primeiro | dossiê seção 6 e 5 | para Novos, o complemento do produto que ele comprou (par de afinidade) vem antes da reposição |
| **Cross-sell** | quem comprou A | para cada âncora A, os B com maior `confidence_a_to_b` e lift ≥ 1,2, `orders_together` ≥ 3 | `affinity.pairs` | um bloco por âncora; se A→B é forte e B→A fraco, só quem comprou A recebe |
| **Queima de estoque** | Hibernando, Em risco (oferta única), promoção de calendário | `idle_stock` por `stock_value` (ou `margem_presa` quando há margem); exclua `qty` null | dossiê seção 8 + estoque | desconto máximo = margem − margem mínima; sem margem, use o teto do segmento e diga que é premissa |
| **Lançamento** | Campeões primeiro (acesso antecipado), depois Fiéis | ordem do usuário; confira no feed (existe, tem imagem, está em estoque) | usuário | lançamento que não está no feed não entra: a peça não pode linkar o que não existe |
| **Mais vendidos** (fallback) | qualquer peça sem objetivo específico (newsletter) | `top_products_by_orders` | dossiê seção 6 | por pedidos, não por receita: receita favorece o caro, pedidos favorece o que o cliente escolhe |

## Por segmento

A política de oferta decide o que **oferecer**; esta tabela decide o que **mostrar**. As duas precisam concordar.

| Segmento | Mostre | Não mostre | Por quê |
|---|---|---|---|
| **Campeão** | lançamento, top por receita, complemento do que ele mais compra | queima de estoque, produto de entrada barato | compra por relacionamento e novidade; desova desvaloriza o status |
| **Fiel** | cross-sell do que já comprou, reposição no ciclo, lançamento (2ª onda) | o mesmo produto que acabou de comprar (salvo consumível) | aumentar ticket e frequência |
| **Novo** | complemento natural do produto de entrada (par de afinidade), guia de uso | lançamento caro, desova | o trabalho é a 2ª compra; o complemento é o caminho mais curto |
| **Em risco** | top por pedidos (o que a loja faz de melhor), lançamentos desde a última compra ("o que mudou") | produto que ele já comprou e não repetiu | precisa de motivo novo para voltar |
| **Hibernando** | best-sellers de ticket baixo, queima com desconto forte | lançamento premium | uma oferta clara e única; a barreira é o preço |
| **Lead** | entrada, mais vendidos por pedidos, prova social | queima | ainda não confia; mostra o que mais gente escolheu |

## Como a margem muda a escolha

Com margem informada (geral ou por item):

- **Cross-sell**: entre dois B com lift e confiança parecidos (diferença < 20%), escolha o de maior margem unitária.
- **Queima**: ranqueie parados por `margem_presa = saldo × preço × margem` e calcule o desconto máximo que mantém a margem mínima desejada (política: `desconto_max = m − margem_mínima − custo_incremental`); produtos cujo desconto necessário supera isso vão para "não desovar por CRM; avaliar outlet/marketplace".
- **Entrada**: não mude o ranking por margem; o objetivo é converter o primeiro pedido, e o produto de entrada ganha depois na recompra.
- **Lançamento**: registre a margem ao lado; a skill de oferta decide se cabe acesso antecipado com brinde.

Sem margem, escreva "sem margem informada: ranking por receita/valor de estoque" no cabeçalho de cada bloco afetado e não estime margem por conta própria.

## Casos que sempre aparecem

- **Loja de um produto só** (ou feed com 3 a 5 itens reais): heróis por objetivo colapsam no mesmo item; faça um único bloco "vitrine" e diga que a diferenciação por segmento tem que vir da mensagem, não do produto.
- **Afinidade fraca** (`multi_item_share` < 20% ou nenhum par com lift ≥ 1,2): sem cross-sell por dados; use categoria complementar por bom senso e marque como premissa.
- **Produto de entrada em ruptura**: é a maior urgência do arquivo; vai para o topo com "repor antes de qualquer campanha de aquisição".
- **Feed por SKU com 40 variações do mesmo produto**: agrupe por título base antes de ranquear, senão as 4 vagas do bloco viram 4 tamanhos da mesma camiseta; escolha a variação com mais saldo como `itemId`.
- **Preço no feed diferente do site**: a peça mostra o preço do feed; se o usuário disser que o site está diferente, o feed está defasado: registre e peça atualização antes de disparar.
