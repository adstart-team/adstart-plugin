# Fases e T-menos de uma campanha de data

O ritmo geral (T-45 → D+7) está em `../../../shared/calendario-varejo-br.md`. Aqui está o que muda de fase para fase: quem recebe, por qual canal, com que oferta e a que horas. Os prazos são padrão do plugin; a estratégia da loja pode encurtar (time pequeno) ou alongar (produto importado, estoque a reservar).

## Sumário

1. [Fases por peso de data](#fases-por-peso-de-data)
2. [O que cada fase faz](#o-que-cada-fase-faz)
3. [Horários e dias](#horários-e-dias)
4. [Cutoff de entrega](#cutoff-de-entrega)
5. [Datas que a loja não explora: como testar](#datas-que-a-loja-não-explora-como-testar)
6. [Exemplo completo: Black Friday 2026, loja de moda](#exemplo-completo-black-friday-2026-loja-de-moda)

## Fases por peso de data

| Fase | ★★★ | ★★ | ★ | Audiência | Canal padrão | Oferta |
|---|---|---|---|---|---|---|
| Preparação (sem envio) | T-45 a T-21 | T-21 a T-10 | T-7 | — | — | oferta por segmento aprovada; heróis conferidos com estoque; cupons criados; preço de referência congelado |
| Aquecimento | T-14 | T-7 | — | engajados (abriu ou clicou em 90 dias) + Campeões e Fiéis | email | nenhuma; conteúdo (guia de presentes, "avise-me", lista VIP) |
| Acesso antecipado | T-7 (até T-3) | T-3 | — | Campeões e Fiéis; tag `vip` | email + WhatsApp (1 por data) | a mesma oferta da abertura, antes; ou brinde exclusivo. Nunca desconto maior que o da base |
| Teaser | T-1 | — | — | quem abriu ou clicou no aquecimento | email (push como reforço) | "começa amanhã"; sem oferta nova |
| Abertura (D) | D, 7h a 9h | D | D | base ativa: Campeão, Fiel, Novo, Em risco; Hibernando só em saldão; Leads com email | email; push | oferta por segmento (tetos); carrinho abandonado em 1 h e 24 h continua rodando |
| Lembrete | meio da janela (D+1 em data de 1 dia; D+3 em "Black November") | D+1 | — | abriu ou clicou e não comprou | email | mesma oferta; prova social, "mais vendidos da campanha" |
| Última chamada | último dia da janela, 10h a 12h | último dia | — | não comprou (`isCustomerPlacedOrder` = não) e engajou em alguma fase | WhatsApp ou SMS para quem não tem; email para o resto | mesma oferta, prazo explícito ("até 23h59") |
| Pós | D+2 a D+7 | D+2 a D+5 | D+2 | quem comprou | email (pós-compra já cobre o transacional) | nenhuma; cross-sell de afinidade, avaliação |
| Review | D+15 | D+10 | D+7 | — | — | `adstart-campaign-review` |

Para ★★ pule teaser e acesso antecipado separado (o aquecimento já leva a oferta a Campeões e Fiéis). Para ★ existe só abertura e, se fizer sentido, pós.

## O que cada fase faz

**Preparação** é a fase que mais atrasa campanhas. T-45 numa ★★★ parece exagero até uma Black Friday sem cupom criado ou com herói em ruptura. Confira, nesta ordem: oferta por segmento aprovada (`ofertas-<slug>.md` ou tetos padrão com o usuário ciente), heróis cruzados com a seção 8 do dossiê, cupons com nome e validade (a plataforma de e-commerce cria; a Adstart só comunica), preço de referência (o menor dos 30 dias antes de D não pode subir), audiências nomeadas.

**Aquecimento** não vende; constrói a lista de quem vai receber o resto. Peça uma ação pequena (clicar no guia, responder "me avisa"): isso define a audiência do teaser e do lembrete e protege a entregabilidade, porque os envios seguintes vão para quem demonstrou interesse.

**Acesso antecipado** é a oferta de status para Campeões e Fiéis. A regra que mais importa: a oferta do VIP nunca é pior que a da base no dia D. Se a base vai ter 15% e o VIP teve 10% em T-7, o VIP aprende a esperar.

**Abertura** é o único envio para a base inteira ativa. Sai cedo (7h a 9h) porque o pico de abertura das lojas brasileiras é no começo da manhã e o carrinho abandonado precisa do dia inteiro para rodar. Hibernando entra só em saldão (janeiro, julho) com a oferta única da jornada de sunset; em Black Friday eles recebem promoção de todo lado e a conversão do CRM não compensa o risco de bounce.

**Lembrete e última chamada** são para quem engajou e não comprou. Enviar última chamada para a base inteira dobra o volume e o descadastro sem dobrar a venda. WhatsApp na última chamada ★★★ é a mensagem paga que mais converte; respeite 1 promocional por semana por pessoa.

**Pós** é onde a data vira relacionamento: avaliação, cross-sell dos pares de maior lift com o que foi comprado, "para você que também é mãe" no Dia das Mães. Sem oferta.

## Horários e dias

- Email promocional: 7h a 9h (abertura), 10h a 12h (última chamada). Evite domingo à noite e segunda cedo em datas que caem no fim de semana: o pico de leitura é segunda à tarde.
- WhatsApp e SMS: `isInBusinessHours` sempre (9h a 20h); nunca domingo.
- 5º dia útil e os dias seguintes convertem melhor para público CLT; fim de mês converte pior (use conteúdo).
- Não dispare promoção em 25/12, 1º/01, Sexta-feira Santa, durante os jogos do Brasil na Copa (11/06 a 19/07/2026) nem no dia de uma tragédia nacional (reagende; a Adstart não faz isso sozinha).
- Datas que caem no fim de semana (Dia das Mães, Dia dos Pais, Dia das Crianças): a abertura é na segunda ou terça da semana anterior, não no dia; o dia é de entrega, não de compra.

## Cutoff de entrega

Para Natal, Páscoa, Dia das Mães, Dia dos Pais e Dia das Crianças, a última data útil de compra depende do prazo da loja (dossiê seção 10, promessas) e dos Correios: em geral 15 a 18/12 para Sul e Sudeste e 10 a 12/12 para Norte e Nordeste no Natal; para as outras datas, 7 a 10 dias antes. Sem a promessa de prazo no dossiê, pergunte ao usuário e escreva o cutoff por região na ficha da campanha. Depois do cutoff: vale-presente, retirada na loja ou "chega depois, mas chega" com honestidade; nunca prometer entrega que a logística não garante, porque a reclamação volta como complaint e derruba a base.

## Datas que a loja não explora: como testar

O dossiê (seção 7) lista as datas fortes do varejo em que a loja não tem pico. Nem toda data é da loja; o teste descobre antes de o time gastar T-45. Regras do teste: peso rebaixado em um nível (★★★ vira ★★: T-21, sem acesso antecipado separado); audiência de Campeões e Fiéis (respondem sem desconto, então o resultado mede a data, não o cupom); oferta de valor, não de preço (frete, brinde, kit); uma métrica combinada antes (receita por email enviado comparada com a média das campanhas dos últimos 90 dias, seção 9); decisão escrita no review: entra no calendário do ano seguinte como ★★★ própria, ou sai.

## Exemplo completo: Black Friday 2026, loja de moda

Período: "Black November" com pico em 27/11 (sexta) e Cyber Monday 30/11. Índice sazonal do dossiê em novembro: usar o da loja; no exemplo, 1,6 (a confirmar com a seção 7 do dossiê real). Oferta por segmento de `ofertas-<slug>.md`.

| T | Data | Fase | Audiência | Canal | Oferta | Herói |
|---|---|---|---|---|---|---|
| T-45 | 13/10 | preparação | — | — | tetos aprovados; preço de referência congelado a partir de 28/10 | top 4 por receita (§6) sem ruptura (§8) |
| T-30 | 28/10 | preparação | — | — | audiências nomeadas; cupons criados na loja; popup "avise-me" no ar | — |
| T-14 | 13/11 | aquecimento | engajados 90 d + Campeão + Fiel | email | nenhuma: guia "o que vai entrar", lista VIP | heróis em teaser |
| T-7 | 20/11 | acesso antecipado | Campeão + Fiel (tag `vip`) | email + WhatsApp | a mesma oferta da base, 3 dias antes; brinde no pedido para Campeão | heróis + lançamento |
| T-1 | 26/11 | teaser | abriu ou clicou no aquecimento | email, push | "amanhã 7h" | — |
| D | 27/11 7h | abertura | base ativa sem Hibernando; Leads com email | email, push | Novo: frete grátis ou 10%; Em risco: até 15%; Fiel: 5%; Campeão: brinde; Lead: 10% na 1ª | 4 heróis |
| D | 27/11 | carrinho | jornada always-on | email 1 h, WhatsApp 24 h | sem cupom no E1 | — |
| D+1 | 28/11 | lembrete | abriu ou clicou e não comprou | email | mesma oferta; "mais vendidos de ontem" | top 4 da campanha (estoque conferido em D) |
| D+3 | 30/11 10h | última chamada (Cyber Monday) | não comprou e engajou | WhatsApp; SMS sem email ou WhatsApp; email para o resto | mesma oferta, "até 23h59" | — |
| D+2 a D+7 | 29/11 a 04/12 | pós | compradores | email | nenhuma; cross-sell por lift, avaliação | pares de maior lift |
| D+15 | 12/12 | review | — | — | `adstart-campaign-review` | — |

Supressões em todas as fases promocionais: comprou há 7 dias (exceto lembrete para quem comprou outra categoria, se a estratégia permitir), problema aberto, descadastrado, bounce, reclamação, tag `sunset`, atacado. Frequência: Campeão recebe T-14, T-7 (email + WhatsApp), D e pós, 1 promocional por semana cumprido; Novo recebe D e, se engajou, D+1 e D+3, somados à 2ª compra que roda em paralelo, 3 toques na semana do pico; a 2ª compra pausa o E3 na semana da Black Friday para não estourar.
