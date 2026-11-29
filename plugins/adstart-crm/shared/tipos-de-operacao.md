# Tipos de operação: o que muda de uma loja para outra

As skills servem para qualquer e-commerce, de qualquer nicho. Para isso, duas coisas precisam ficar separadas:

- **Vertical** é o que a loja vende (moda, pet, ferramentas, eletrônicos). Decide o vocabulário, as datas do calendário e o que vale coletar na CDP.
- **Tipo de operação** é como e com que frequência o cliente compra. Decide quais jornadas valem a pena, qual ciclo de recompra usar quando não dá para medir e que tipo de oferta faz sentido.

Os padrões do plugin (ciclo de 60 dias, tetos de desconto, a jornada de 2ª compra como prioridade) descrevem o varejo de consumo com recompra. Em outra operação eles cedem ao dado da loja e, sem dado, às regras deste arquivo.

## 1. Como reconhecer

Leia do dossiê (seções 3, 4 e 6) e registre na seção 3: "Tipo de operação: <um ou mais> (<o dado que sustenta>)". Uma loja pode ter mais de um.

| Tipo | Sinais no dado |
|---|---|
| **Reposição** (consumível: ração, suplemento, café, cosmético, limpeza, insumo) | intervalo entre compras curto e regular; muitos clientes com 2+ pedidos; produtos de recompra marcados como consumível |
| **Sazonal ou de coleção** (moda, calçados, decoração, presentes) | receita concentrada em poucos meses ou datas; catálogo que muda; recompra existe, mas sem ritmo fixo |
| **Durável ou de ticket alto** (móveis, eletro, eletrônicos, ferramentas e máquinas, colchões, bikes) | poucos clientes com 2+ pedidos; ticket alto; parcelamento longo; um item por pedido |
| **B2B, atacado ou revenda** | compradores com CNPJ; pedidos grandes e regulares; poucos clientes respondem por muita receita; pedido mínimo ou tabela de preço |
| **Assinatura ou recorrência** (clube, plano, envio programado) | pedidos do mesmo cliente em intervalo fixo; cobrança recorrente |
| **Catálogo curto** (um produto ou poucos SKUs) | poucas dezenas de itens ativos; quase todos os pedidos com o mesmo produto |
| **Sem entrega física** (digital, serviço, ingresso, retirada) | frete zero; sem estoque; sem status de transporte |

Se o dado não decide, pergunte de uma vez: de quanto em quanto tempo o cliente volta a comprar, se a loja vende para empresa ou revenda e se tem assinatura.

## 2. O que muda em cada tipo

| Tipo | Ciclo C quando não dá para medir | Jornadas que mandam | O que sai do plano | Oferta e canal |
|---|---|---|---|---|
| Reposição | 45 dias | reposição pelo ciclo de cada produto, 2ª compra, recorrência (se a loja tiver) | campanha de novidade toda semana | conveniência antes de desconto: kit, frete, compra programada |
| Sazonal ou de coleção | 90 dias | lançamento, datas do calendário, cross-sell, saldão do que parou | reposição por ciclo fixo | acesso antecipado e motivo ("chegou a linha nova") antes de cupom |
| Durável ou de ticket alto | 180 dias | pré-venda (navegação e carrinho, com atendimento humano), pós-compra (uso, instalação, garantia), acessórios e consumíveis do que foi comprado, avaliação e indicação | 2ª compra como prioridade; reativação por desconto de quem comprou há poucos meses | parcelamento, frete, garantia; contato pessoal em vez de cupom |
| B2B, atacado ou revenda | o que o usuário declarar | reposição por cliente, carteira (quem parou de pedir), linha ou tabela nova | cupom de varejo; régua de carrinho genérica | condição comercial e contato do vendedor; WhatsApp antes de email |
| Assinatura ou recorrência | o intervalo do plano | entrada no plano, aviso de envio ou cobrança, falha de pagamento, pausa em vez de cancelamento, upgrade | 2ª compra e reativação por recência para quem está ativo | benefício de permanência; assinante ativo fica fora das promoções do avulso |
| Catálogo curto | medido, ou o que o usuário declarar | 1ª compra, uso e resultado, recompra do mesmo item, indicação, kit | cross-sell por afinidade; vitrine de recomendação; heróis por categoria | kit e quantidade antes de desconto |
| Sem entrega física | medido, ou o que o usuário declarar | acesso e uso, agendamento, renovação | status de pedido e de entrega; frete grátis como oferta; ruptura e produtos parados | bônus e prazo de acesso |

Os números de ciclo são premissas do plugin, a confirmar com a loja. Sem saber o tipo, vale o padrão de 60 dias. Em todos os casos o dossiê diz de onde veio o número (`repurchase_cycle_source`: `observed`, `declared` ou `default`).

## 3. Regras para todas as skills

- **O dado da loja vence o padrão do plugin.** Ciclo observado, sazonalidade própria, margem informada e segmentos do usuário valem mais que qualquer número deste plugin.
- **Antes de aplicar um padrão que depende do tipo, pergunte.** Ciclo de recompra, janela da 2ª compra e teto de oferta: se o usuário não souber, use o padrão do tipo e marque como premissa.
- **Jornada que não faz sentido para o tipo sai do plano, com o motivo escrito.** Não fica como "bloqueada", que dá a entender que um dia vai entrar.
- **Operação mista é mais de uma base.** Varejo e atacado, avulso e assinatura: audiências separadas, políticas separadas. Nunca um plano médio.
- **Seção que não se aplica diz "não se aplica".** Estoque numa loja de serviço, frete num produto digital: é diferente de "não disponível", que pede uma integração.
- **Os exemplos são ilustração.** Onde uma skill fala de tamanho, coleção ou ração, troque pelo equivalente da loja: a dúvida que trava a compra, a novidade, o item de reposição.
- **Vertical fora das listas** (`cdp-por-vertical.md`, coluna "Quem vende mais" do calendário): siga a seção "Quando a vertical não está aqui" e a sazonalidade própria da loja.
