# Biblioteca de jornadas always-on

Dez jornadas que cobrem o ciclo de vida inteiro de um cliente de e-commerce. Cada uma traz gatilho, etapas com timing e canal, condição de saída, oferta permitida por segmento, dependência de dado, KPI e os nós que o `adstart-journey-builder` usa para montar o grafo. Os timings são **padrão do plugin**: ajuste ao ciclo C e às janelas p25/p50/p75 da seção 5 do dossiê e registre o ajuste na estratégia. As ofertas seguem `../../../shared/politica-de-oferta.md`; os segmentos, `../../../shared/rfm-e-segmentos.md`.

## Sumário

0. Status de pedido (transacional; base obrigatória)
1. [Regras comuns a todas](#regras-comuns-a-todas)
2. [Boas-vindas (Lead)](#1-boas-vindas-lead)
3. [Carrinho abandonado](#2-carrinho-abandonado)
4. [Navegação abandonada](#3-navegação-abandonada)
5. [Pós-compra](#4-pós-compra)
6. [2ª compra (Novo)](#5-2ª-compra-novo)
7. [Reposição no ciclo (Fiel)](#6-reposição-no-ciclo-fiel)
8. [Reativação (Em risco)](#7-reativação-em-risco)
9. [Resgate de alto valor (high_value_at_risk)](#8-resgate-de-alto-valor)
10. [VIP (Campeão)](#9-vip-campeão)
11. [Sunset (Hibernando)](#10-sunset-hibernando)
12. [Tabela-resumo: gatilhos, nós e dependências](#tabela-resumo)

## Regras comuns a todas

- **Base obrigatória**: status de pedido (jornada 0) e carrinho abandonado (jornada 2) entram na proposta da estratégia **sempre que ainda não existem na Adstart**, antes de qualquer outra, mesmo que a nota de priorização não as coloque no topo; a única exceção é dependência de dado (SDK sem carrinho, pedidos sem status), que vira pendência com dono.
- **Uma jornada por vez por cliente, com prioridade fixa**: carrinho > 2ª compra ou reposição > reativação > resgate > boas-vindas > VIP > sunset. Status de pedido e pós-compra rodam em paralelo porque são transacionais e não contam na pressão de contato.
- **Supressões obrigatórias** em toda etapa promocional: comprou nos últimos 7 dias; pedido com problema aberto; descadastrado; bounce; reclamação. O nó `isCustomerPlacedOrder` resolve a primeira; as demais vêm da audiência.
- **Horário comercial** (`isInBusinessHours`) para WhatsApp e SMS sempre; email pode sair cedo (7h a 9h), que é quando o dossiê costuma mostrar o pico de abertura.
- **Cooldown de reentrada**: um cliente que saiu de uma jornada sem comprar só reentra na mesma jornada depois de 14 dias (carrinho: 7). Sem isso, quem abandona carrinho três vezes na semana recebe nove emails.
- **Canal por disponibilidade**: `hasCustomerEmail` decide se E1 é email; sem email e com opt-in de WhatsApp, WhatsApp vira E1; sem nenhum dos dois, o cliente fica fora da jornada e entra na lista de "captura de contato".
- **Conteúdo antes de oferta**: a primeira etapa de qualquer jornada não tem desconto. O dossiê (seção 10) diz qual objeção responder; a resposta é a mensagem.

## 0. Status de pedido (transacional; base obrigatória com o carrinho)

| Campo | Valor |
|---|---|
| Segmento | todo cliente com pedido novo, qualquer segmento |
| Por que é base | é a comunicação que o cliente mais quer e a que mais reduz atendimento ("cadê meu pedido?", "meu boleto venceu?"); junto com o carrinho abandonado, entra **sempre** na proposta da estratégia quando ainda não existe, mesmo que o dossiê não a pontue, e não conta na pressão de contato |
| Gatilho na Adstart | **não existe gatilho de status de pedido** (`trigger` aceita só `cart`, `audience`, `unauthenticatedDevice`; verificado em 10 nov 2026). O jeito é **uma audiência por status** (relação `orders` com `status` igual ao valor e `date inLast 2 days`) e uma campanha `continuous` + `newMembersOnly` por audiência, 1 nó por canal |
| Os cinco status mínimos | **aguardando pagamento** (boleto ou Pix pendente): link e prazo de pagamento no D0 e lembrete no D+1; **aprovado**: confirmação com prazo de entrega e o que vem a seguir; **despachado / em transporte**: código e link de rastreio; **entregue**: confirmação, como usar e cuidar (a objeção de tamanho ou qualidade da seção 10), canal de troca; **cancelado**: aviso com o motivo quando houver, reembolso e prazo, caminho de volta (atendimento ou "refazer o pedido") sem oferta |
| Canal | WhatsApp quando há opt-in (é onde o cliente quer receber status) e email sempre; SMS só para "aguardando pagamento" sem WhatsApp. Transacional: fora da conta promocional |
| Saída | nenhuma; cada status é uma campanha de um toque (duas para pagamento pendente) |
| Oferta permitida | nenhuma, em nenhum status; "cancelado" não recebe cupom de consolo |
| Dependência de dado | pedidos integrados com status atualizado em tempo útil; os **valores de `status`** da loja (coluna `status` do CSV de pedidos do dossiê, ou um `preview_audience_customers` por valor; famílias já vistas: `PAYMENT_PENDING`, `PAYMENT_APPROVED`, `INVOICED`, `DELIVERED`, `CANCELED`, mas cada plataforma tem as suas); **latência da agregação de audiência** a conferir na loja antes de prometer "na hora"; e saber se a plataforma de e-commerce **já envia** o email transacional de cada status, para a Adstart complementar (WhatsApp, voz da marca, rastreio) em vez de duplicar |
| KPI | contatos "cadê meu pedido" ÷ pedidos (do cx-review); boletos pagos após lembrete; abertura (alta por natureza; abaixo de 40% é problema de entrega) |
| Nós | por status: audiência `<Loja> | Status | <status>` → `isInBusinessHours`? (só para WhatsApp) → WhatsApp ou email → fim. Pagamento pendente: email/WhatsApp D0 → espera 24 h → `isCustomerPlacedOrder`? (pagou = pedido aprovado) → lembrete |

## 1. Boas-vindas (Lead)

| Campo | Valor |
|---|---|
| Segmento | Lead (cadastro sem compra) |
| Gatilho | novo cadastro (popup, checkout iniciado sem compra, opt-in de WhatsApp, cadastro na loja) |
| Condição de entrada | `hasCustomerPlacedAnyOrder` = não |
| Etapas | E1 imediato, email: promessa da marca, prova social e 3 best-sellers de entrada (dossiê seção 6, "produtos de entrada"). E2 D+2, email: a objeção dominante da seção 10 respondida (guia de tamanho, prazo de entrega, troca). E3 D+5, email: incentivo de 1ª compra só se a loja já trabalha com isso (dossiê seção 10, promessas) e com prazo de 7 dias |
| Canal | email; WhatsApp como E1 quando o lead só tem telefone e deu opt-in; popup onsite de captura alimenta a entrada |
| Saída | 1º pedido (`isCustomerPlacedOrder` = sim) → entra em Pós-compra e 2ª compra; fim de E3 → vai para a base de newsletter |
| Oferta permitida | 10% na 1ª compra ou frete grátis, um dos dois, opcional; nunca mais de 3 emails em 7 dias |
| Dependência de dado | email ou opt-in de WhatsApp do lead; produtos de entrada; kit de marca |
| KPI | conversão em 1ª compra em 30 dias (premissa do plugin: 3%); taxa de captura de email |
| Nós | `hasCustomerEmail` → email E1 → espera 2 d → email E2 → espera 3 d → `isCustomerPlacedOrder`? sim: sair; não: email E3 |

## 2. Carrinho abandonado

| Campo | Valor |
|---|---|
| Segmento | qualquer, com regra de oferta por segmento |
| Gatilho | trigger `cart` da Adstart (carrinho aberto há 1 h sem checkout) |
| Condição de entrada | `customerCartIsOpen` = sim e não comprou |
| Etapas | E1 +1 h, email: lembrete com os itens do carrinho, frete e parcelamento, **sem cupom**. E2 +24 h, WhatsApp (se `isInBusinessHours` e não comprou): pergunta curta, 1 botão para o carrinho; sem WhatsApp, email. E3 +72 h, email: objeção respondida + prova; oferta só aqui e só para Lead, Novo ou Em risco |
| Canal | E1 email, E2 WhatsApp (alta intenção: é a mensagem paga que mais se paga), E3 email; push como reforço de E1 para quem tem app |
| Saída | compra, carrinho fechado ou fim de E3; cooldown 7 dias |
| Oferta permitida | Campeão e Fiel: nenhuma (só frete, se a loja já dá); Novo e Lead: frete grátis ou 10% em E3; Em risco: até 15% em E3; Hibernando: segue a oferta única da jornada de sunset |
| Dependência de dado | SDK capturando `add_to_cart`/`checkout` (dossiê seção 9, `tracking_captures_cart`); sem isso, a jornada fica bloqueada e a ação é "instalar o SDK" |
| KPI | taxa de recuperação (premissa do plugin: 10% das sessões); receita recuperada |
| Nós | trigger cart → espera 1 h → `customerCartIsOpen`? → email E1 → espera 23 h → `isCustomerPlacedOrder`? não → `isInBusinessHours`? → WhatsApp E2 → espera 48 h → email E3 |

## 3. Navegação abandonada

| Campo | Valor |
|---|---|
| Segmento | qualquer identificado |
| Gatilho | 2+ `product_viewed` do mesmo produto ou categoria em 24 h, sem `add_to_cart`, cliente identificado |
| Etapas | E1 D+1, email: o produto visto, 2 complementos por afinidade (seção 6) e a objeção da categoria. Só 1 toque |
| Canal | email; nunca WhatsApp (intenção baixa demais para uma mensagem paga) |
| Saída | `add_to_cart` (entra em Carrinho), compra ou 7 dias; cooldown 14 dias |
| Oferta permitida | nenhuma, para nenhum segmento |
| Dependência de dado | `product_viewed` com `customer_identified` no SDK (seção 9) |
| KPI | clique; conversão em 7 dias |
| Nós | audiência dinâmica (viu produto, não adicionou) → espera 1 d → `isCustomerPlacedOrder`? não → email E1 |

## 4. Pós-compra

| Campo | Valor |
|---|---|
| Segmento | todos que compraram (1ª compra ou repetida) |
| Gatilho | audiência Novo ou "comprou nos últimos 7 dias" (`continuous`, `newMembersOnly`); os avisos de status (aprovado, despachado, entregue) são da jornada 0, esta cuida do conteúdo e do cross-sell depois da entrega |
| Etapas | D+1 do pedido: como usar e cuidar (a objeção de qualidade ou tamanho da seção 10 entra aqui; reduz troca). D+7 da entrega estimada: pedido de avaliação. D+14: cross-sell dos 2 itens com maior lift com o que comprou (seção 6), sem desconto |
| Canal | status por email e WhatsApp (transacional, o cliente quer receber); conteúdo e cross-sell por email |
| Saída | próximo pedido reinicia a jornada; não há saída por tempo |
| Oferta permitida | nenhuma; nem para Novo (desconto no dia seguinte à 1ª compra desvaloriza o que ele acabou de pagar) |
| Dependência de dado | status de pedido integrado; afinidades calculadas; promessas da loja (prazo, troca) para não prometer o que não existe |
| KPI | avaliações por pedido; taxa de troca; clique no cross-sell. Não conta na pressão promocional |
| Nós | audiência comprou → espera 1 d → email como usar → espera 6 d → `hasOpenTicket`? → email avaliação → espera 7 d → email cross-sell (grafo 3 da biblioteca do journey-builder) |

## 5. 2ª compra (Novo)

| Campo | Valor |
|---|---|
| Segmento | Novo (F = 1, R ≤ 1,5 × C) |
| Gatilho | 1º pedido entregue; relógio começa na data do pedido |
| Etapas | E1 em p25 do tempo até a 2ª compra (seção 5; sem p25, 0,5 × C), email: o complemento natural do 1º produto (afinidade), sem desconto. E2 em p50 (ou C), email: prova social e parcelamento, "quem comprou X voltou para Y". E3 em 1,2 × C, email: incentivo com prazo até 1,5 × C. E4 em 1,4 × C, WhatsApp só para quem abriu ou clicou em E1 a E3: última chamada |
| Canal | email; WhatsApp só em E4 e só para engajados |
| Saída | 2º pedido (vira Fiel); R > 1,5 × C sem compra → entra em Reativação como Em risco |
| Oferta permitida | E1 e E2 nenhuma; E3 e E4: 10% ou frete grátis, um dos dois, prazo dentro de 1,5 × C |
| Dependência de dado | C observado (seção 4; se `default`, as janelas são premissa); p25/p50 (seção 5); afinidades (seção 6) |
| KPI | % de Novos com 2ª compra em 1,5 × C (premissa do plugin: 8%); tempo médio até a 2ª compra |
| Nós | audiência Novo → espera p25 → email E1 → espera até p50 → `isCustomerPlacedOrder`? → email E2 → espera até 1,2 × C → email E3 → espera → engajou? → WhatsApp E4 |

## 6. Reposição no ciclo (Fiel)

| Campo | Valor |
|---|---|
| Segmento | Fiel (e Campeão, sem oferta) que comprou um produto de recompra |
| Gatilho | pedido com produto de recompra (seção 6, "produtos de recompra"); relógio no ciclo do produto (intervalo mediano entre compras do mesmo item, se o dossiê tiver; senão C) |
| Etapas | E1 em 0,9 × ciclo, email: "está na hora", recompra em 1 clique, tamanho e variação já escolhidos. E2 em 1,1 × ciclo, push (quem tem app) ou WhatsApp para alto valor: lembrete curto |
| Canal | email; push ou WhatsApp em E2 |
| Saída | compra do produto ou da categoria; fim de E2; reinicia no próximo pedido |
| Oferta permitida | Fiel: frete grátis acima do ticket médio + 20%, cashback 3 a 5%; 5% só em data ★★★. Campeão: nenhuma, brinde no máximo |
| Dependência de dado | produtos de recompra identificados (consumíveis, tamanhos infantis que crescem, itens de uso contínuo); ciclo por produto ou C |
| KPI | conversão da reposição (premissa do plugin: 10%); receita por Fiel no período |
| Nós | audiência Fiel + comprou produto X → espera 0,9 × ciclo → `isCustomerPlacedOrder`? → email E1 → espera 0,2 × ciclo → push/WhatsApp E2 |

## 7. Reativação (Em risco)

| Campo | Valor |
|---|---|
| Segmento | Em risco (1,5 × C < R ≤ 3 × C), sem `high_value_at_risk` |
| Gatilho | R cruza 1,5 × C (audiência dinâmica "não comprou há mais de 1,5 × C dias") |
| Etapas | E1 D0, email: "o que mudou desde sua última compra" com os 4 produtos de maior lift com o que comprou, sem cupom. E2 D+7, email: prova social e frete grátis com prazo de 7 dias. E3 D+14, WhatsApp (ou SMS para quem não tem) : última chamada com o teto do segmento e prazo de 3 dias |
| Canal | email, email, WhatsApp/SMS |
| Saída | compra (volta a Fiel ou Novo); 3 toques sem resposta → espera até R > 3 × C e entra em Sunset. Nunca mais de 3 toques em 30 dias |
| Oferta permitida | E1 nenhuma; E2 frete grátis; E3 até 15% ou frete + brinde, com prazo |
| Dependência de dado | C; afinidades; audiência por recência (filtro nativo "última compra") |
| KPI | reativados em 30 dias (premissa do plugin: 5%); receita de reativação |
| Nós | audiência Em risco → email E1 → espera 7 d → `isCustomerPlacedOrder`? não → email E2 → espera 7 d → não comprou → `isInBusinessHours` → WhatsApp E3 |

## 8. Resgate de alto valor

| Campo | Valor |
|---|---|
| Segmento | `high_value_at_risk` (ex-Campeão ou alto M que passou de 1,5 × C) |
| Gatilho | flag `was_champion` ou M no top 20% e R > 1,5 × C |
| Etapas | E1 D0, WhatsApp pessoal (ou ligação, se houver gente): mensagem do dono ou do atendimento, sem oferta, perguntando o que aconteceu. E2 D+5, email: novidade da categoria preferida + benefício médio com prazo. E3 D+12, WhatsApp: última chamada |
| Canal | WhatsApp primeiro: é o único segmento em que a mensagem paga de abertura se justifica pelo valor por cliente |
| Saída | compra; resposta no WhatsApp (vai para atendimento); 3 toques → Sunset |
| Oferta permitida | até 15% ou frete + brinde; brinde surpresa é melhor que desconto para quem já pagava preço cheio |
| Dependência de dado | flag `high_value_at_risk` (seção 4); capacidade humana: acima de ~200 clientes vira template de WhatsApp e a conversão cai para a de Em risco |
| KPI | reativados (premissa do plugin: 15% com contato humano); receita recuperada |
| Nós | audiência alto valor em risco → `isInBusinessHours` → WhatsApp E1 → espera 5 d → `isCustomerPlacedOrder`? não → email E2 → espera 7 d → WhatsApp E3 |

## 9. VIP (Campeão)

| Campo | Valor |
|---|---|
| Segmento | Campeão (R ≤ 1,5 × C, F ≥ 3, M top 20%) |
| Gatilho | entrada no segmento |
| Etapas | E1 D0, email: reconhecimento e o que o status dá (acesso antecipado, brinde no próximo pedido, canal direto). Contínuo: acesso antecipado T-7 em toda data ★★★ e lançamento; pedido de avaliação e indicação a cada 2 pedidos; newsletter normal suprimida se houver conteúdo VIP na mesma semana |
| Canal | email; WhatsApp para o acesso antecipado de datas ★★★ (1 por data) |
| Saída | R > 1,5 × C → sai do VIP e entra em Resgate de alto valor |
| Oferta permitida | 0% de desconto; brinde, frete, acesso antecipado, atendimento prioritário. Nunca o cupom de reativação da base |
| Dependência de dado | segmentação RFM atualizada; lista de lançamentos ou coleções do período (usuário); estoque reservado para o acesso antecipado (seção 8) |
| KPI | uplift de gasto por Campeão (premissa do plugin: 10%); avaliações e indicações; retenção no segmento |
| Nós | audiência Campeão → email E1 → tag "vip" → (campanhas de calendário leem a tag para o T-7) |

## 10. Sunset (Hibernando)

| Campo | Valor |
|---|---|
| Segmento | Hibernando (R > 3 × C) |
| Gatilho | R cruza 3 × C, ou 3 toques de Reativação sem resposta |
| Etapas | E1 D0, email: uma oferta forte e única, clara, prazo de 7 dias; `high_value` Hibernando recebe vale em R$ em vez de %. E2 D+5, email só para quem abriu E1: lembrete. Sem abertura em 30 dias → frequência cai para 1 envio por mês; 90 dias sem abrir → suprimido de promocionais (transacional continua) |
| Canal | email apenas; WhatsApp e SMS não entram (custo e risco de denúncia para quem não responde) |
| Saída | compra (volta a Novo ou Fiel); supressão aos 90 dias sem abertura |
| Oferta permitida | até 20% uma vez, ou vale-compra em R$; nunca repetir a oferta no mês seguinte |
| Dependência de dado | métricas de abertura por cliente (eventos de campanha) para a regra dos 90 dias |
| KPI | reativados (premissa do plugin: 2%); queda de bounce e reclamação na base inteira, que é o objetivo real |
| Nós | audiência Hibernando → email E1 → espera 5 d → abriu? sim → email E2 → espera 30 d → não abriu → tag "sunset" (as audiências promocionais excluem a tag) |

## Tabela-resumo

| Jornada | Gatilho na Adstart | Nós de decisão | Dado que destrava | Oferta máxima |
|---|---|---|---|---|
| Status de pedido | uma audiência por status (relação `orders`: `status` + `date inLast 2 days`), `continuous` + `newMembersOnly`; **sem gatilho nativo** | `isInBusinessHours` (WhatsApp), `isCustomerPlacedOrder` (pagamento pendente) | pedidos com status; valores de `status` da loja; latência da audiência | nenhuma |
| Boas-vindas | audiência Lead / popup | `hasCustomerEmail`, `isCustomerPlacedOrder` | email ou opt-in | 10% ou frete (opcional) |
| Carrinho | trigger `cart` | `customerCartIsOpen`, `isCustomerPlacedOrder`, `isInBusinessHours` | SDK com carrinho | por segmento, só em E3 |
| Navegação | audiência dinâmica (viu produto) | `isCustomerPlacedOrder` | `product_viewed` identificado | nenhuma |
| Pós-compra | audiência Novo / comprou (`continuous`, `newMembersOnly`) | `hasOpenTicket` | afinidades; promessas da loja | nenhuma |
| 2ª compra | audiência Novo + espera | `isCustomerPlacedOrder` | C, p25/p50, afinidades | 10% ou frete em E3/E4 |
| Reposição | audiência Fiel + produto | `isCustomerPlacedOrder` | produtos de recompra, ciclo | frete, cashback; 5% só ★★★ |
| Reativação | audiência Em risco | `isCustomerPlacedOrder`, `isInBusinessHours` | C, recência | 15% em E3 |
| Resgate | audiência alto valor em risco | `isInBusinessHours` | flag `high_value_at_risk`, capacidade humana | 15% ou frete + brinde |
| VIP | audiência Campeão | — | RFM atualizado, lançamentos, estoque | 0% (brinde, acesso) |
| Sunset | audiência Hibernando | abriu? (evento) | aberturas por cliente | 20% uma vez ou vale |
