---
name: adstart-offer-policy
description: 'Escreve a política de oferta de uma loja cliente da Adstart - teto de desconto por segmento (Campeão, Fiel, Novo, Em risco, Hibernando, Lead) ajustado à margem informada pelo usuário, cadência de promoções, regras de cupom (nomenclatura, validade, mínimo, exclusões), limiar de frete grátis comparado ao ticket médio, brinde, cashback, acesso antecipado, guardrails de margem, o que nunca oferecer e o modelo da seção de oferta do message brief - e entrega `ofertas-{loja}.md`. Use sempre que o usuário perguntar quanto de desconto dar, "posso dar cupom pra quem", "qual o teto de desconto", "regras de cupom", "frete grátis acima de quanto", "política de promoções", "como não queimar margem no CRM", "o que oferecer para cliente em risco/novo/VIP" ou pedir a oferta de uma campanha ou jornada específica, mesmo sem dizer "política". Sem margem informada, usa tetos conservadores e diz isso. Só decide e documenta - não cria cupom, campanha nem executa nenhuma action do MCP.'
---

# Política de oferta (adstart-offer-policy)

Desconto é o jeito mais caro de resolver um problema de CRM, e o mais fácil de dar sem perceber: uma skill de email coloca 15% para "ajudar a converter", outra manda frete grátis no mesmo dia, e em três meses a base só compra com cupom. Esta skill escreve a política que impede isso: um documento por loja (`ofertas-<slug>.md`) com o teto de cada segmento, as regras de cada mecânica e a forma de preencher a seção "Oferta" de todo message brief. As skills de calendário, de peça e o `adstart-journey-builder` leem a política e não decidem oferta por conta própria.

Tudo é **decisão em papel**. Cupons são criados na plataforma de e-commerce pela loja; campanhas, pela camada produzir, depois da aprovação. Nenhuma action do MCP é executada; a única leitura permitida é `preview_audience_customers` (query), para dimensionar quantas pessoas um teto alcança quando isso mudar a decisão.

## Antes de começar

Leia uma vez por sessão (caminhos relativos a esta pasta):

- `../../shared/politica-de-oferta.md`: os princípios, a tabela padrão por segmento, as formas de oferta da mais barata à mais cara, a pressão de contato e a fórmula dos guardrails. Esta skill **ajusta** essa tabela para a loja; não a reescreve.
- `../../shared/formato-dossie.md`: esta skill usa as seções 3 (ticket médio, frete médio, mix de pagamento, parcelamento), 4 (segmentos e ticket por segmento), 6 (produtos de entrada, heróis), 8 (parados, para saldão) e 10 (promessas da loja: frete grátis acima de X, Pix, parcelamento, cupom de 1ª compra).
- `../../shared/rfm-e-segmentos.md`: quem é quem e o que cada segmento quer ouvir. Se o dossiê tiver a tabela "Segmentos do usuário" (loja com segmentação própria, importada por `adstart-crm-import`), valem os nomes e as regras dela: seção "Segmentos do usuário" desse arquivo. A política de cada segmento do usuário é a do segmento do plugin mais próximo; tetos que ele já declarou em `ofertas-<slug>.md` importado valem como estão.
- `../../shared/message-brief.md`: a seção "Oferta" que esta skill preenche.
- `../../shared/calendario-varejo-br.md`, "Regras legais": preço de referência de 30 dias, CDC, cupom com regras escritas.

Quando calcular tetos, abra `references/guardrails-de-margem.md`; para cupons, frete, brinde, cashback e acesso antecipado, `references/mecanicas-e-cupons.md`; na hora de escrever, `references/template-ofertas.md`.

## Fluxo

### 1. Entradas

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Com arquivos de mais de uma loja na pasta, a loja é a do pedido ou a padrão do registro, nunca a do arquivo mais recente. Localize `dossie-<slug>.md` (obrigatório) e `estrategia-<slug>.md` (opcional: diz quais jornadas e campanhas vão precisar de oferta). Sem dossiê, peça `adstart-business-360`; sem ticket médio não há limiar de frete nem mínimo de cupom que faça sentido.
2. Pergunte ao usuário, de uma vez, o que o dossiê não tem: margem bruta média (e por categoria, se variar muito), custo médio de envio que a loja absorve, margem mínima aceitável depois da oferta, custo unitário de um brinde possível, cupons já em circulação (código, valor, validade) e se há programa de cashback ou fidelidade. Explique em uma linha por que cada um importa; sem margem a política é conservadora e precisa dizer isso.
3. Leia as promessas da loja na seção 10 (frete grátis acima de X, 3% no Pix, 6x sem juros, cupom de 1ª compra): elas já são política em vigor. A nova política as confirma, ajusta ou sinaliza conflito, nunca as ignora; uma peça que promete frete grátis acima de R$ 150 quando o site diz R$ 199 gera reclamação.

### 2. Guardrails de margem

Com margem informada, calcule o teto por segmento com `references/guardrails-de-margem.md`: `desconto_max = margem_bruta − margem_mínima − custo_incremental`, onde o custo incremental é frete absorvido, brinde ou taxa de cashback da mesma peça. Compare com os tetos padrão de `politica-de-oferta.md` e fique com o **menor**; a política existe para proteger a margem, não para encontrar o desconto máximo. Sem margem, mantenha os tetos padrão e escreva no documento, em destaque, "tetos padrão do plugin; ajuste com a margem real". Registre o cálculo com os números, para o usuário auditar.

### 3. Teto e cadência por segmento

Monte a tabela por segmento (Campeão, Fiel, Novo, Em risco, `high_value_at_risk`, Hibernando, Lead): oferta padrão, teto, quando o teto pode ser usado (só em ★★★, só na última etapa da jornada, uma vez por período), intervalo mínimo entre ofertas e o que nunca fazer. Use a seção 4 do dossiê para dar peso: se Campeões são 8% da base e 40% da receita, a linha deles é a mais importante do documento e a mais restritiva. Use o ticket médio por segmento para converter percentuais em R$ e checar se a oferta compra alguma coisa (10% sobre R$ 90 é R$ 9; frete grátis vale mais e custa parecido).

### 4. Mecânicas

Com `references/mecanicas-e-cupons.md`, defina para a loja:

- **Cupons**: nomenclatura padrão (`<USO><VALOR>-<MÊSANO>`, ex.: `VOLTA15-NOV26`), validade curta e escrita, mínimo de pedido acima do ticket médio (seção 3), exclusões (lançamentos, combos já com desconto, atacado), não cumulativo com Pix e com outras promoções, um código por campanha para atribuição.
- **Frete grátis**: limiar = ticket médio × 1,2 (regra de `politica-de-oferta.md`) comparado com a promessa atual do site (seção 10) e com o frete médio (seção 3); recomende um valor e diga o que muda se o usuário mantiver o atual.
- **Brinde, cashback, vale-compra, parcelamento, acesso antecipado**: quando cada um é melhor que desconto, custo por pedido e para que segmento.
- **Saldão**: só para itens parados da seção 8, só em janeiro e julho (ou pós-Natal), com desconto que pode passar do teto do segmento porque o custo é o estoque parado, não a margem da venda.

### 5. O que nunca oferecer

Liste em um bloco próprio, porque é o que as skills de peça mais tentam fazer: cupom no E1 de carrinho abandonado; desconto percentual para Campeão; desconto no dia seguinte à 1ª compra; cupom sem prazo, sem mínimo ou sem exclusões; cumular cupom + frete + cashback na mesma peça fora de Black Friday com margem calculada; "exclusivo" enviado para a base inteira; repetir a oferta de sunset no mês seguinte; prometer frete ou prazo diferente do que o site diz; desconto calculado sobre preço inflado nos 30 dias anteriores.

### 6. Seção "Oferta" do message brief

Escreva o modelo que toda campanha e jornada copia: o que (uma mecânica só), teto do segmento e teto aplicado, aprovado por (nome ou "pendente"), prazo com data, regras (mínimo, exclusões, não cumulativo, preço de referência), código do cupom, custo estimado da oferta (teto × ticket × audiência × conversão esperada, com as premissas) e o registro que vai para a `description` da campanha. Dê um exemplo preenchido para uma jornada e um para uma campanha de calendário da própria loja, com os números do dossiê. Se a estratégia já existe, preencha a seção "Oferta" de cada jornada listada nela.

### 7. Escrever e entregar

Preencha `references/template-ofertas.md` sem pular seção, salve `ofertas-<slug>.md` na pasta atual e mostre no chat a tabela de tetos, as três regras que mais mudam em relação ao que a loja faz hoje e as pendências (margem, cupons a criar, aprovação). Próximos passos: `adstart-campaign-calendar` passa a usar esta política nos briefs; as skills de peça e o `adstart-journey-builder` leem a seção "Oferta" dos briefs e registram segmento, oferta, teto, prazo e aprovador na `description` de cada template e campanha.

## Quando não há estratégia ainda

A política pode nascer antes da estratégia (o usuário costuma perguntar "quanto posso dar?" cedo). Nesse caso, preencha os tetos e as mecânicas normalmente e deixe a seção "Ofertas por jornada e campanha" com as jornadas padrão da biblioteca (`../adstart-crm-strategy/references/jornadas-always-on.md`), marcadas "a confirmar na estratégia". Quando a estratégia chegar, ela lê esta política; não há conflito, só ordem.

## Armadilhas

- Tratar os tetos padrão como verdade: são premissa do plugin. Sem margem informada, o documento diz isso no topo, não só nas premissas.
- Percentual sem converter em R$: em ticket baixo, vale-compra em R$ custa menos e converte mais; em ticket alto, parcelamento em destaque resolve sem custo.
- Cupom público (de influenciador, de página) somado ao cupom de CRM: pergunte quais existem; a política lista os que já circulam e proíbe cumular.
- Frete grátis abaixo do ticket médio derruba o ticket; acima demais não é percebido. 1,2 × ticket médio é o ponto de partida, e o dossiê tem o número.
- Loja com Pix a 3%: desconto de CRM não cumula com Pix, e a peça precisa dizer isso, senão o atendimento recebe a cobrança.
- `high_value_at_risk` recebe brinde ou contato pessoal antes de desconto; quem pagava preço cheio não precisa de 15%, precisa de atenção.
- Política sem exemplo preenchido: as skills de peça copiam o modelo literalmente; se ele vier vazio, inventam. Os dois exemplos (jornada e campanha) usam números da própria loja.
- Dossiê de prontidão (sem pedidos): não há ticket médio nem segmentos; entregue só os princípios, as promessas do site e a lista do que nunca oferecer, e diga que os tetos esperam o dossiê com pedidos.

## Arquivos

- `references/guardrails-de-margem.md`: fórmula, exemplo calculado, regras conservadoras sem margem, custo de cada mecânica.
- `references/mecanicas-e-cupons.md`: cupons (nomenclatura, validade, mínimo, exclusões), frete, brinde, cashback, vale, parcelamento, acesso antecipado, saldão, regras legais.
- `references/template-ofertas.md`: template de `ofertas-<slug>.md` e o modelo da seção "Oferta" do brief.
- `evals/evals.json`: prompts de teste.
