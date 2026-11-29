# Orçamento de frequência por pessoa

A regra de `../../../shared/politica-de-oferta.md` é simples: 2 emails promocionais por semana por cliente (1 para Campeões), 1 WhatsApp promocional por semana, 7 dias entre promoções para a mesma audiência. O difícil é cumprir a regra quando jornadas always-on e campanhas de calendário rodam ao mesmo tempo e ninguém soma. Este método soma. Limite usado neste plugin: **2 a 3 toques promocionais por pessoa por semana contando jornadas e campanhas** (premissa do plugin; ajuste se a loja tiver dado de descadastro por frequência).

## O que conta e o que não conta

Conta: toda mensagem promocional ou de relacionamento com CTA de compra, em qualquer canal, vinda de jornada (2ª compra, reposição, reativação, resgate, sunset, carrinho E3, boas-vindas E3) ou de campanha (aquecimento, acesso antecipado, abertura, lembrete, última chamada, newsletter).

Não conta: transacional (confirmação, rastreio, entrega), pós-compra de conteúdo (como usar, avaliação), carrinho E1 e E2 (o cliente pediu ao deixar o carrinho), respostas de atendimento, popup onsite (tem a própria regra: 1 por sessão, cooldown 7 dias).

## Toques típicos das jornadas, por segmento e semana

Valores esperados quando a jornada está ativa, com os timings padrão de `../../adstart-crm-strategy/references/jornadas-always-on.md`. Ajuste ao C da loja.

| Segmento | Jornadas que o alcançam | Toques/semana esperados | Observação |
|---|---|---|---|
| Lead | boas-vindas (3 em 7 dias, só E3 conta) | 1 na primeira semana; 0 depois | newsletter entra depois do E3 |
| Novo (até 1,5 × C) | 2ª compra (E1 em p25, E2 em p50, E3 em 1,2 × C, E4 em 1,4 × C) | ~1 a cada 2 semanas; 1 na semana de E3 e E4 | com C = 60 dias, E3 cai na semana 10 e E4 na 12 |
| Fiel | reposição (E1 0,9 × ciclo, E2 1,1 × ciclo) | 0 a 1 | só para quem comprou produto de recompra |
| Campeão | VIP (E1 uma vez; acesso antecipado por data ★★★) | 0 a 1 | teto do segmento é 1/semana no total |
| Em risco | reativação (D0, D+7, D+14) | 1 por semana durante 3 semanas | depois zero até virar Hibernando |
| Alto valor em risco | resgate (D0 WhatsApp, D+5, D+12) | 1 por semana durante 2 semanas | WhatsApp consome a cota semanal do canal |
| Hibernando | sunset (D0, D+5 só para quem abriu) | 1 na primeira semana; depois 1/mês | suprimido de campanhas após 90 dias sem abrir |

## A grade semanal

Para cada semana do período, uma linha por segmento com: toques de jornada esperados (tabela acima, ajustada) + toques de campanha do calendário (contar cada fase que alcança o segmento) = total. Marque em vermelho o que passa de 3 (ou de 1 para Campeões; ou de 1 WhatsApp).

Exemplo, semana da Black Friday (23 a 29/11/2026), loja com C = 60 dias:

| Segmento | Jornadas | Campanha BF (fases que o alcançam) | Total | Ação |
|---|---|---|---|---|
| Campeão | 0 | T-1 teaser (email), D (email), D+1 lembrete | 3 | passa de 1: Campeão não recebe teaser nem lembrete (já teve T-7); fica só D |
| Fiel | reposição E1 para parte (1) | T-1, D, D+1 | 4 | reposição pausa na semana; lembrete só para quem clicou → 3 |
| Novo | 2ª compra E3 para a coorte de setembro (1) | D, D+1 | 3 | ok; E3 da 2ª compra adia uma semana para a coorte que cairia em D |
| Em risco | reativação E2 (1) | D, D+1 | 3 | ok se o lembrete for só para engajados |
| Hibernando | 0 | — (fora da BF) | 0 | ok |
| Lead com email | 0 | D | 1 | ok |

## Regras de resolução, na ordem

1. **Jornada vence campanha** quando as duas disputam a mesma pessoa no mesmo dia, exceto na abertura de uma ★★★, quando a campanha vence e a etapa da jornada adia 7 dias (a jornada é a receita recorrente; a ★★★ é o pico que a loja planejou).
2. **Carrinho vence tudo**: quem está em jornada de carrinho não recebe campanha naquele dia.
3. **Estourou por campanha**: tire a fase menos valiosa para aquele segmento (teaser → lembrete → aquecimento), nunca a abertura nem a última chamada.
4. **Estourou por duas campanhas na mesma semana**: funda as duas (um envio, dois ângulos) ou mova a de menor índice sazonal próprio para a semana seguinte; se não couber, ela vira conteúdo sem CTA de compra (não conta).
5. **Estourou por canal (2 WhatsApp na semana)**: o de menor intenção vira email. Ordem de intenção: carrinho > última chamada ★★★ > resgate de alto valor > acesso antecipado > reposição.
6. **Campeão acima de 1**: mantenha o acesso antecipado e corte o resto; Campeão sente spam antes dos outros e vale mais.

## Registro

Cada ajuste vai para a seção "Ajustes de frequência" de `calendario-<slug>.md` com: semana, segmento, o que estourou, o que foi feito. O `adstart-journey-builder` lê isso para configurar as esperas e as supressões por tag, e o `adstart-campaign-review` confere depois se o descadastro subiu nas semanas em que o total chegou a 3.
