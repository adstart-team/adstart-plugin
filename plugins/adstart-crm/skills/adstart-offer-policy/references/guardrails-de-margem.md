# Guardrails de margem

A fórmula de `../../../shared/politica-de-oferta.md` é `desconto_max = m − margem_mínima_desejada − custo_incremental`. Este arquivo mostra como aplicá-la por segmento, o que fazer sem margem e quanto custa cada mecânica, para que o teto de cada linha da política tenha uma conta por trás.

## Entradas e de onde vêm

| Entrada | Símbolo | Origem | Se faltar |
|---|---|---|---|
| Margem bruta média (sobre a receita, após custo do produto e impostos sobre venda) | m | usuário; por categoria se variar mais de 10 pontos | tetos padrão; política marcada como conservadora |
| Margem mínima que a loja aceita depois da oferta | m_min | usuário; sem resposta, use 50% de m como premissa e diga | 50% de m |
| Custo de envio médio que a loja absorve quando dá frete grátis | f | usuário, ou frete médio do dossiê §3 como aproximação | frete médio §3 |
| Ticket médio geral e por segmento | T | dossiê §3 e §4 | obrigatório; sem dossiê não há política |
| Custo unitário do brinde | b | usuário | sem brinde na política |
| Taxa e resgate esperado do cashback | c, r | usuário; r padrão 60% (premissa do plugin) | custo = c × r |

## Cálculo por segmento

O teto de cada segmento é o **menor** entre o padrão da tabela de `politica-de-oferta.md` e o que a margem permite. Para a mesma peça, só um incentivo entra no custo incremental (princípio "um incentivo por vez"); frete grátis condicionado conta como custo só nos pedidos abaixo do limiar antigo.

Exemplo com números fictícios, para mostrar a conta (na política real, cada número cita o dossiê ou o usuário):

- m = 42% (usuário), m_min = 21% (50% de m, premissa), f = R$ 18 (dossiê §3, frete médio), T = R$ 160 (dossiê §3).
- Frete grátis custa f / T = 18 / 160 = 11,3% do pedido médio.
- Teto por margem, sem outro incentivo: 42 − 21 = **21%**.
- Teto por margem, com frete grátis na mesma peça: 42 − 21 − 11,3 = **9,7%** (arredonde para baixo: 9%).

| Segmento | Padrão do plugin | Permitido pela margem | Teto da loja | Observação |
|---|---|---|---|---|
| Campeão | 0% | 21% | **0%** | o padrão manda; brinde ou frete no máximo |
| Fiel | 5% em ★★★ | 21% | **5%** em ★★★ | padrão é o menor |
| Novo | 10% ou frete | 21% / 9% com frete | **10%** ou frete grátis, um dos dois | nunca os dois na mesma peça (9% com frete é pior que 10% sem) |
| Em risco | 15% ou frete + brinde | 21% | **15%** | frete + brinde = 11,3% + b/T; com b = R$ 8, 16,3%, acima de 15 → use brinde ou frete |
| `high_value_at_risk` | 15% ou frete + brinde | 21% sobre ticket maior | **brinde + frete** antes de %, 15% no último toque | ticket do segmento (§4) muda a conta: frete pesa menos |
| Hibernando | 20% uma vez ou vale R$ | 21% | **20%** uma vez, ou vale de 0,2 × T em R$ | uma vez por período; depois sunset |
| Lead | 10% na 1ª (opcional) | 21% | **10%** ou frete | só se a loja já trabalha com cupom de 1ª compra (§10) |

Se m fosse 30%: m_min = 15%, teto por margem = 15%, e Hibernando cairia de 20% para 15% (ou vale de 0,15 × T); Em risco com frete + brinde (16,3%) passaria do teto, então só frete ou só 15%. É esse tipo de ajuste que o usuário quer ver explicado.

## Sem margem informada: regras conservadoras

1. Use os tetos padrão da tabela de `politica-de-oferta.md` como estão.
2. Escreva no topo de `ofertas-<slug>.md`: "Tetos padrão do plugin; a loja não informou margem. Ajuste com a margem real antes de qualquer campanha com desconto acima de 10%."
3. Não permita cumular frete grátis com percentual em nenhum segmento, nem em Black Friday, porque não há como calcular o custo.
4. Prefira mecânicas de custo conhecido: frete grátis condicionado (custo = f), brinde (custo = b), vale-compra em R$ (custo fixo). Percentual só em Em risco (último toque) e Hibernando (uma vez).
5. Marque como aprovação pendente: "margem bruta média e margem mínima aceitável", bloqueando qualquer peça com desconto acima de 10%.

## Custo de cada mecânica por pedido (para o brief)

| Mecânica | Custo por pedido convertido | Quando compensa |
|---|---|---|
| Conteúdo, acesso antecipado, parcelamento em destaque | 0 | sempre primeiro |
| Brinde | b (fixo) | ticket alto: b/T pequeno; controla o mínimo |
| Frete grátis acima de X | f nos pedidos que antes pagavam frete; 0 nos que já tinham | quando frete é a objeção (§10) e X ≥ 1,2 × T |
| Cashback c% | c × r × T (só custa se voltar) | Fiel: compra a 2ª visita |
| Vale-compra R$ V | V (fixo), com mínimo ≥ 2 × V | ticket baixo; Hibernando de alto valor |
| Cupom p% | p × T, e sobe se o cliente aumenta o pedido para usar | último recurso; sempre com prazo, mínimo, exclusões |

## Custo total estimado de uma oferta (linha obrigatória no brief)

`custo = audiência × conversão esperada × custo por pedido`, com a conversão da seção 11 do dossiê (ou histórico do usuário) e a audiência da seção 4 (ou do preview). Ao lado, a receita esperada `audiência × conversão × T_segmento` e a margem esperada `receita × m − custo`. Se a margem esperada for negativa ou menor que a de não fazer nada (o segmento compraria parte disso sem oferta: use 1/3 da conversão como premissa de "compraria de qualquer jeito"), a oferta não entra; conteúdo entra.

## Teste do mínimo

Antes de usar o teto, a política pede teste: metade da audiência com o teto, metade com 5 pontos a menos (ou frete em vez de %). O `adstart-journey-builder` monta o ramo A/B; o `adstart-campaign-review` decide. Registre na política qual segmento já tem resultado de teste e qual ainda usa o teto como premissa.
