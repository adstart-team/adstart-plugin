# Política de oferta por segmento

Desconto é o jeito mais caro de resolver um problema de CRM. Esta política existe para que a loja ofereça **o mínimo necessário para cada segmento agir**, proteja a margem e não ensine a base a esperar cupom. Os percentuais são tetos padrão; a skill `adstart-offer-policy` ajusta por loja a partir da margem informada pelo usuário. Sem margem informada, use os tetos como estão e diga que são premissa. Os tetos descrevem o varejo de consumo com recompra; em operação de ticket alto, B2B ou assinatura a oferta muda de natureza (`tipos-de-operacao.md`).

## Princípios

1. **Valor antes de desconto.** Frete grátis, brinde, acesso antecipado, parcelamento, conteúdo e atendimento resolvem a maioria dos casos. Desconto percentual é o último recurso.
2. **Quem compra sem desconto não recebe desconto.** Campeões e Fiéis compram por relacionamento; um cupom para eles é margem jogada fora e treina a espera.
3. **Oferta com prazo e com motivo.** "15% até domingo porque chegou a linha nova" converte mais e queima menos que "15% sempre".
4. **Um incentivo por vez.** Nunca cumule cupom + frete grátis + cashback na mesma peça, a não ser em Black Friday com margem calculada.
5. **Preço de referência honesto.** O desconto é sobre o menor preço dos últimos 30 dias (ver `calendario-varejo-br.md`, "Regras legais").
6. **Teste o mínimo.** Antes de dar 15%, teste 10% com metade da audiência. A diferença de conversão raramente paga os 5 pontos.

## Tabela por segmento

| Segmento | Oferta padrão | Teto de desconto | O que nunca fazer |
|---|---|---|---|
| **Campeão** | acesso antecipado, novidade em primeira mão, brinde surpresa no pedido, convite para programa VIP/indicação, pedido de avaliação | 0% (brinde ou frete, no máximo) | mandar o mesmo cupom de reativação da base; prometer "exclusivo" e mandar para todos |
| **Fiel** | cross-sell de complemento, reposição no ciclo (C), frete grátis acima do ticket médio +20%, cashback pequeno (3 a 5%) | 5% (só em data ★★★) | cupom percentual fora de data; mais de 1 promoção por semana |
| **Novo** | pós-compra útil (como usar, como cuidar, como acertar na próxima escolha), complemento natural do 1º produto, incentivo para a 2ª compra **com prazo dentro de 1,5 × C** | 10% ou frete grátis (um dos dois) | desconto no dia seguinte à 1ª compra (desvaloriza o que acabou de pagar); promoção genérica antes de o pedido chegar |
| **Em risco** | "o que mudou desde sua última compra", prova social, benefício médio com prazo de 7 dias; se `high_value_at_risk`, contato humano ou WhatsApp pessoal | 15% ou frete grátis + brinde | mais de 3 toques em 30 dias; cupom sem prazo |
| **Hibernando** | uma oferta forte e única, clara, com prazo curto; depois sunset (reduz a 1 envio/mês ou para) | 20% (uma vez) ou vale-compra em R$ | insistir: cada envio para quem não abre derruba a entregabilidade de toda a base |
| **Lead** (cadastro sem compra) | boas-vindas com a promessa da marca, best-sellers, prova social; cupom de 1ª compra só se a loja já trabalha com isso | 10% na 1ª compra (opcional) | série de boas-vindas com mais de 3 emails em 7 dias |

## Formas de oferta, da mais barata para a mais cara

1. **Conteúdo e utilidade**: guia de escolha (tamanho, medida, compatibilidade), como usar, o que combina com o quê. Custa zero e reduz troca.
2. **Acesso antecipado**: mesma oferta, antes dos outros. Custa zero e dá status.
3. **Parcelamento sem juros em destaque**: muda a percepção de preço sem mudar o preço.
4. **Brinde**: custo fixo e baixo, percepção alta; controla o ticket mínimo.
5. **Frete grátis condicionado** (acima de X): sobe o ticket médio; X = ticket médio × 1,2.
6. **Cashback**: desconto que só custa se o cliente voltar (e volta).
7. **Vale-compra em R$**: melhor que % para ticket baixo; limita o custo.
8. **Cupom percentual**: o mais caro e o que mais treina a base. Sempre com prazo, mínimo e exclusões.

## Pressão de contato

| Canal | Limite sugerido | Observação |
|---|---|---|
| Email promocional | 2 por semana por cliente; 1 por semana para Campeões | emails transacionais e de jornada (pós-compra) não contam |
| WhatsApp | 1 promocional por semana; respostas de atendimento à parte | custo por mensagem e risco de bloqueio: priorize Em risco de alto valor e carrinho |
| Popup onsite | 1 por sessão, com cooldown de 7 dias | — |
| Intervalo entre promoções para a mesma audiência | ≥ 7 dias | exceção: Black Friday (3 dias) |

Supressões obrigatórias em toda promoção: comprou nos últimos 7 dias; pedido com problema aberto (atraso, troca em andamento); descadastrado; bounce; reclamação (complaint).

## Guardrails de margem

Se o usuário informar a margem bruta média (m) e o custo de envio médio, a skill de oferta calcula o teto por segmento como `desconto_max = m − margem_mínima_desejada − custo_incremental`. Sem esses dados, valem os tetos da tabela e a frase "tetos padrão do plugin; ajuste com a margem real" entra no documento.

## Premissas padrão do plugin (a confirmar com a loja)

Valores que `adstart-offer-policy` usa quando a loja não informa o dado. São **premissas do plugin**, não regras da loja: todo documento que as usa diz isso ao lado do número, e a skill pergunta ao usuário antes de qualquer peça com desconto acima de 10%. Detalhe em `skills/adstart-offer-policy/references/`.

| Premissa | Valor padrão | Onde entra |
|---|---|---|
| Nomenclatura de cupom | `<USO><VALOR>-<MMMAA>`, maiúsculas, sem espaço, até 15 caracteres (`VOLTA10-NOV26`, `SAUDADE15-NOV26`, `BLACK15-NOV26`, `VALE30-NOV26`); um código por campanha e por segmento quando os tetos diferem | toda peça com cupom; atribuição no review |
| Margem mínima aceitável após a oferta (m_min) | 50% da margem bruta média informada (m) | `desconto_max = m − m_min − custo_incremental` |
| Taxa de resgate de cashback (r) | 60% do cashback concedido é usado | custo do cashback = c × r × ticket |
| Custo de frete absorvido (f) | frete médio do dossiê (seção 3) | custo do frete grátis nos pedidos abaixo do limiar antigo; limiar recomendado = ticket médio × 1,2 |
| Validade de cupom | jornadas: 7 dias a partir do envio; campanhas de data: a janela da campanha; sunset: 7 dias | prazo na peça e na base de conhecimento do cupom |
| "Compraria de qualquer jeito" | 1/3 da conversão esperada | margem esperada da oferta no brief |

Sem margem informada valem os tetos da tabela por segmento acima, sem cumular frete grátis com percentual em nenhum segmento.

## Registro

Toda oferta criada por uma skill da camada "produzir" registra segmento, oferta, teto aplicado, prazo, supressões e o nome de quem aprovou na `description` do template de email e no brief da campanha (campanhas não têm `description` no MCP; o nome da campanha leva o código do cupom). Isso evita que a mesma base receba dois cupons diferentes no mesmo dia por skills diferentes.
