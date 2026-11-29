# Limiares, premissas padrão e regras de ruído

Valores de referência do e-commerce brasileiro para ler os números quando o benchmark do MCP não cobre a métrica. São **faixas de bolso**, não metas: sempre que `benchmark_snapshots` tiver a métrica, o benchmark do setor vence e o relatório diz qual fonte usou. Quando o número da loja cai fora da faixa, isso é um sinal para investigar, não uma sentença.

## Funil (visita → pagamento)

| Etapa | Faixa típica | Fora da faixa costuma ser |
|---|---|---|
| Sessão → viu produto | 40 a 60% | abaixo: tráfego errado, home ruim, busca interna fraca |
| Viu produto → carrinho | 8 a 15% | abaixo: preço, frete na PDP, foto/descrição, ruptura, avaliações |
| Carrinho → checkout | 40 a 60% | abaixo: frete caro revelado no carrinho, cupom que não funciona, cadastro obrigatório |
| Checkout → pedido fechado | 50 a 70% | abaixo: erro técnico, formas de pagamento, campos demais, mobile |
| Pedido fechado → pago | 75 a 90% (todos os métodos) | abaixo: boleto alto no mix, antifraude agressivo, recusa de emissor |
| Sessão → pedido pago (conversão geral) | 0,8 a 2,0% (mobile menor, desktop maior; nichos de recompra chegam a 3 a 4%) | benchmark: `GOOGLE_ANALYTICS_SESSION_CONVERSION_RATE` |

## Pagamento

| Métrica | Faixa | Leitura |
|---|---|---|
| Pix: gerados que foram pagos | 70 a 90% | abaixo de 65%: Pix expirando rápido ou cliente comparando preço |
| Cartão: aprovação | 75 a 90% | abaixo de 70%: antifraude ou emissor; acima de 95% com chargeback alto: antifraude frouxo |
| Boleto: pagos | 30 a 50% | cada 10 pontos de boleto no mix derrubam a aprovação geral em 5 a 7 pontos; lembrete de boleto (CRM) recupera 5 a 10 pontos |
| Mix de métodos (pedidos) | Pix 35 a 50%, cartão 40 a 55%, boleto 5 a 10% | boleto acima de 15% pede Pix com incentivo |
| Parcelas médias no cartão | 3 a 6 | ticket alto com 1x: oportunidade de parcelamento |
| Cancelados ÷ pedidos fechados | < 5% | acima: pagamento, fraude ou estoque (cancelamento por falta) |
| Devolvidos ÷ pedidos pagos | moda e calçados 5 a 15%; demais 2 a 5% | acima: tamanho, descrição, qualidade, prazo |

## Frete

| Métrica | Faixa | Leitura |
|---|---|---|
| Frete cobrado ÷ ticket | < 10 a 12% | acima: o carrinho vai abandonar na hora que o frete aparece |
| Pedidos com frete grátis | 30 a 60% | 100% com ticket baixo: a loja está pagando frete demais; 0%: perdendo conversão |
| Limiar de frete grátis | ≈ 1,2 × ticket médio | abaixo do ticket: pouco efeito; muito acima: ninguém alcança |

## Mídia

| Métrica | Faixa | Fonte preferida |
|---|---|---|
| % de mídia (gasto ÷ receita) | 10 a 20% | `ADSTART_ECOM_MEDIA_PERCENTAGE` |
| MER (receita total ÷ gasto) | 5 a 10 | `ADSTART_ECOM_GLOBAL_ROAS` |
| Ponto de equilíbrio do ROAS | 1 ÷ margem bruta (40% → 2,5); saudável 1,5× (3,75) | margem do usuário |
| Meta: CTR de link | 1 a 2% | `FACEBOOK_CTR` |
| Meta: CPM | R$ 20 a 60 (sobe 30 a 80% em novembro) | `FACEBOOK_CPM` |
| Meta: CPC de link | R$ 1 a 3 | `FACEBOOK_CPC` |
| Meta: ROAS reportado | 3 a 6 em e-commerce maduro | `FACEBOOK_ROAS` |
| Google Search: CTR | 3 a 6%; Shopping 0,7 a 1,5% | `GOOGLE_CTR` |
| Google: ROAS reportado | 4 a 8 | `GOOGLE_CONVERSIONS_VALUE_BY_COST` |
| Frequência (Meta) | < 3 por semana em prospecção | criativo cansado acima disso |
| Concentração | top campanha > 60% do gasto = risco | — |

Regra de decisão de verba: aumentar só quando (a) o ROAS marginal (comparação entre semanas ou conjuntos com verba diferente) está acima do ponto de equilíbrio, (b) a conversão do site está estável ou subindo e (c) não há ruptura nos produtos anunciados. Cortar quando o ROAS da campanha ficou abaixo do ponto de equilíbrio por 14 dias com gasto relevante (> 5% da verba).

## Tráfego e SEO

| Métrica | Faixa | Leitura |
|---|---|---|
| Orgânico ÷ sessões | 20 a 40% | abaixo de 15%: dependência de mídia; queda > 20% MoM sem sazonalidade: indexação, penalização, migração |
| Conversão do orgânico vs pago | orgânico ≥ pago | orgânico muito abaixo: páginas de entrada erradas (blog) |
| Direto ÷ sessões | 10 a 25% | salto súbito: perda de UTM ou tag |
| Email/CRM ÷ receita | 15 a 30% | abaixo de 10%: jornadas básicas desligadas |
| Mobile ÷ sessões | 65 a 80% | conversão mobile ≈ 50 a 60% da do desktop; abaixo de 40%: checkout mobile quebrado |

## Produtos e estoque

| Sinal | Leitura |
|---|---|
| Produto do top 20 (receita de B) com saldo 0 ou negativo em A | ruptura do herói: alerta vermelho; receita perdida ≈ venda média diária em B × dias em ruptura × preço |
| Saldo e sem venda em 90 dias | parado: candidato a queima (CRM Hibernando, liquidação) |
| Feed: `availability` OUT_OF_STOCK > 15% dos itens ou `item_status` invalid > 10% | anúncios de catálogo (Shopping, Advantage+) perdendo alcance |
| Top 10 produtos > 60% da receita | concentração alta: a ruptura de 1 derruba o mês |

## CRM

Limiares de `adstart-campaign-review`: bounce > 2%, reclamação > 0,1%, descadastro > 0,5% por envio, entrega < 97%, abertura < 10%. Jornadas básicas (boas-vindas, carrinho, pós-compra, recompra, reativação) ausentes ou pausadas são oportunidade.

## Premissas padrão desta skill (declarar sempre que usadas)

| Premissa | Padrão | Onde entra |
|---|---|---|
| Margem bruta média | 40% | ponto de equilíbrio do ROAS, ganho, custo do desconto |
| Família "aprovado" | PAYMENT_APPROVED, INVOICED, DELIVERED (+ RETURNED e PARTIALLY_RETURNED contam como pagos e depois devolvidos) | receita e pedidos |
| Dias imaturos | últimos 2 dias do período (pedidos ainda pendentes) | aviso de maturidade |
| Fuso | Brasília (UTC−3) | `order_time` |
| Receita recuperável de uma etapa do funil | receita de A × (taxa da etapa no melhor patamar ÷ taxa em A − 1), mantendo as demais | ranking de restrição |
| Melhor patamar conhecido | o melhor entre B, YoY e p50 do benchmark (quando a métrica existe) | ranking de restrição |
| Receita perdida por ruptura | venda média diária do SKU em B × dias com saldo ≤ 0 em A × preço médio pago | estoque |
| Compras no Meta | um só `action_type` (omni_purchase > purchase > offsite_conversion.fb_pixel_purchase) | mídia |
| Cliente novo | `user_email` (ou telefone) sem pedido aprovado antes do período, em todo o histórico exportado | CAC, novos vs recorrentes |
| Receita atribuída a CRM | canal Email do GA4; sem GA4, `utm_source` em {email, adstart, whatsapp, sms, push} na navegação | CRM |

## Ruído e significância

- **Contagens** (pedidos, compras, cliques, sessões pequenas): diferença é ruído quando |A − B| < 2 × √(A + B). O script marca `noise: true` e o relatório escreve "dentro do ruído".
- **Taxas** (conversão, aprovação, CTR): teste z de duas proporções; só é mudança com p < 0,05 e pelo menos 100 observações em cada lado.
- **Valores** (receita, ticket): sem teste exato; use a regra dos pedidos (se o número de pedidos é ruído, a receita também é) e a variação relativa (abaixo de 5% em base pequena, trate como estável).
- Em períodos de 7 dias com menos de 100 pedidos, compare com a média de 4 semanas em vez de só com a semana anterior.

## Comparação justa: checklist

1. A e B têm o mesmo número de dias? Se não (meses), reporte também receita por dia.
2. Quantos sábados e domingos tem cada um? Diferença de 1 fim de semana vale 3 a 6% em muitas lojas.
3. Há data do calendário varejista ou promoção da loja em A ou em B? Liste.
4. A termina há menos de 2 dias? Marque pedidos pendentes como imaturos.
5. Houve mudança de medição (tag, plataforma, SDK, catálogo de produtos, nome de campanha)? Pergunte.
6. Existe YoY? Se sim, a leitura de performance usa o YoY para sazonalidade e o B para tendência.
