# Estratégia de CRM

Quando ler: pedidos amplos ("monta meu CRM", "quero vender mais no Natal", "liga o básico", "reativa quem sumiu", "por onde começo"), plano ou metas de CRM, ordem das automações, RFM e segmentos. Datas, frequência, brief e oferta: `references/calendario-e-ofertas.md`.

A estratégia decide onde o CRM ganha dinheiro no período, em que ordem e com que regras, para que quem produz não precise perguntar de novo. Tem de ser desta loja (ciclo, segmentos, estoque, sazonalidade, tipo de operação); "ligar boas-vindas e carrinho" genérico não serve. Planejar não executa nada: durante o plano, a única leitura é `preview_audience_customers`, para o tamanho real de uma audiência.

## 1. Pedidos amplos: modo e cadeia

Classifique o pedido, proponha em 3 a 5 linhas e siga. Não pergunte "qual modo?". Em dúvida, o mais barato que entrega o pedido, com a alternativa em uma linha.

| Modo | Pedido típico | Cadeia | Portões |
|---|---|---|---|
| setup | "monta meu CRM", "do zero", "por onde começo" | diagnóstico (`analises.md`) → audiências medidas → estratégia → oferta → calendário → audiências → voz → peças (email primeiro) → automações | 1, 2, 3, 4 |
| campanha | "campanha de Dia das Mães", "vender mais no Natal", "reativa quem sumiu" | diagnóstico só se faltar → ficha da data + oferta → audiências por fase → peças → campanha `once` | 2, 3, 4 |
| always-on | "liga o básico", "carrinho e boas-vindas" | o que já existe na Adstart → base obrigatória → ordem de ativação → oferta → audiências → peças → automações `continuous` | 2, 3, 4 |
| review | "o que está funcionando?", "como foi a Black Friday?" | review (`analises.md` ou `atendimento.md`) → ajustes → bases de conhecimento | 3 se peça nova; 4 se reativar |
| peça | "cria um email de carrinho" | direto ao canal (`email.md`, `whatsapp-sms-push.md`, `onsite.md`) | nenhum: rascunho e para |
| importar | "já tenho estratégia / segmentos / régua", "migrando do Klaviyo", "pula o diagnóstico" | material colado + `contexto-da-loja` → diagnóstico declarado → modo pedido, sem refazer o que veio | 1 vira uma linha |

- "Me ajuda a vender mais": always-on se há automações por ligar; senão campanha da próxima ★★★.
- "Reativa quem sumiu": pontual (Em risco e Hibernando) ou contínua; pergunte no portão 2, recomendando a pontual se a loja não tem automações. Bounce acima de 2% põe limpeza e sunset na frente.
- "Raio-x", "quanto dá pra ganhar": só diagnóstico e portão 1. "Quais datas aproveitar": calendário, para no portão 2. "Quanto de desconto posso dar": só política de oferta, perguntando a margem.
- Peça que contradiz a política (cupom no E1 de carrinho, desconto para Campeão, SMS como primeira peça): uma pergunta antes, com a regra e a alternativa.

Ponto de partida de cada conversa: marca, oferta, estratégia, metas e regras do `contexto-da-loja`. O objetivo do período, os produtos para crescer, proteger, lançar ou tirar do estoque, a relação com desconto, o que já funcionou e o tempo de quem toca o CRM (seções 5 e 7) decidem a prioridade e o tamanho do plano: time com pouco tempo recebe menos automações e mais bem feitas. Se o objetivo do período estiver em branco num pedido amplo, ele é a primeira pergunta do portão 1, com a sua recomendação pelo diagnóstico; o que já existe na Adstart pelo MCP (`list_message_campaigns` sempre com `statuses`, `list_audiences`, templates; status de pedido criado na interface aparece com trigger `orderStatusChanged`); o que o usuário colar. Diga em uma linha o que vai reaproveitar. Nunca peça que ele mantenha um documento.

Primeiro ciclo: as automações do primeiro mês (máximo 3; as cinco campanhas de status contam como uma) mais as campanhas com data a menos de 45 dias. O resto fica para as próximas rodadas.

**Diga na primeira resposta**: tudo nasce rascunho e nada vai ao ar pela skill; email, campanha e popup se publicam e ativam na interface da Adstart, pelo usuário, depois de revisar; o template de WhatsApp é a exceção, vai para a Meta ao ser criado e não se apaga pelo MCP. Quem opera loja de cliente: mostre ao cliente antes de ativar. Avise cedo só o que afeta a cadeia: ativação, cooldown, `entryMode`, domínio e UTM só na interface; cupom se cria na plataforma de e-commerce e a peça só promete cupom que existe; feed com itens de teste ou menos de 3 itens reais tira a vitrine; SDK sem carrinho bloqueia o carrinho; CDP se estrutura na interface; status de pedido não tem gatilho nativo; audiência criada não se apaga; loja sem pedidos vira prontidão.

## 2. Os quatro portões

Em cada um: resumo de 10 a 20 linhas, decisões com recomendação, todas as perguntas de uma vez com o motivo em meia linha, e pare. Nada de audiência, template, popup ou campanha antes do portão 2; nada vai ao ar pela skill, nem depois do 4. Pergunte só o que o `contexto-da-loja` e o MCP não respondem.

```
## Portão <n>: <Diagnóstico | Plano | Peças | Pronto para ativar> · <Loja> · <dd/mm/aaaa>
Feito: <3 a 6 linhas, com ids>   Reaproveitado: <contexto, Adstart, material>
Para decidir: 1. <decisão> · opções: <a | b> · recomendação: <a, porque ...>
Preciso de você: <pergunta> (<por que importa>)
Avisos: <o que o MCP não faz, ainda não dito>   Se aprovar: <próximo passo>
```

"Aprovado" sem mais aceita as recomendações; registre isso no resumo seguinte.

1. **Diagnóstico**: resumo, top 5 oportunidades (segmento, tamanho, receita potencial, premissa), fontes faltantes e o que destravam, veredito do feed, divergência RFM calculado × nativo (acima de 50% na base: conferir integração de clientes). Perguntar: vertical se não clara; histórico que mude premissas; app e número de WhatsApp; lançamentos. Com diagnóstico já feito ou declarado, vira uma linha e não para.
2. **Plano** (tudo que custa dinheiro): objetivos com baseline; ordem de ativação com status; calendário do primeiro mês ou ficha da campanha; tetos por segmento (marcar "padrão Adstart" sem margem); audiências com total real (marcar abaixo de 50); semana mais carregada da grade. Decidir: ordem (máx. 3 no mês), datas, tetos e cupons, canais, audiências (mais a de supressão por opt-in). Perguntar num bloco: margem média e mínima; cupons em circulação (código, valor, validade, mínimo, exclusões); quem aprova oferta; consentimento por canal e fonte; frete absorvido e brinde; produtos proibidos e lançamentos; limiar de frete grátis; logo, cor e fonte se o site não deu. Com WhatsApp: aprovar o plano é aprovar o envio do template à Meta. "Não sei" para margem ou cupom: tetos padrão e "sem cupom", declarado em todo brief. Entregue o plano também como página (`plano-html.md`): partida, estratégia e automações desenhadas, públicos, matriz, agenda com cada envio em rascunho, já desenhado no modelo de email da loja (`loja.email`, com os produtos da vitrine buscados no feed), e as perguntas deste portão em `confirmacoes`.
3. **Peças**: kit e voz em poucas linhas; audiências criadas (nome, id, `customersCount`); uma linha por peça (canal, nome exato na interface, id, status); conferência de voz por campanha (`voz-e-copy.md`): promessa, oferta, prazo, tratamento ou assinatura divergentes voltam antes da automação. Feche com: nada disto chegou ao cliente final. Atualize a página do plano: o `documento` de cada email (comece pelo que o script exporta com `--exportar-documentos` e refine pelo `email.md`), as peças de WhatsApp, SMS e push, as respostas do portão 2; depois de criar, o `preview_html` e o id de cada peça.
4. **Pronto para ativar**: por campanha, gatilho e agendamento (Brasília), audiência e tamanho, a automação em texto, só os itens abertos do checklist (`jornadas.md`) em bloqueantes e avisos, data do review, base de conhecimento do cupom, e o que o usuário faz na interface para ativar. A skill não ativa: "liga" ou "ativa", em qualquer momento da conversa, vira esse checklist, nunca uma chamada ao MCP. A página do plano vai com `portao: 4`, os bloqueantes em `feito` e o passo a passo da interface no `cta`.

Perfil experiente (traz material, cita ferramenta, "minha régua"): forma curta, nomes de segmento dele, sem explicar o básico; as perguntas não encolhem. Ninguém pula portão; a forma mínima é 5 linhas mais as perguntas. Agência e grupo: `carteira.md`.

Ao fim de cada modo:

```
## CRM <Loja> · <modo> · <dd/mm/aaaa>
Criado: <tipo> `<nome>` · id `<id>` · status <draft | in-edition | pending>
Aguardando você: <item> → <interface / e-commerce / Meta / responder aqui>
Próximos passos: <dd/mm> <ação> (inclui a data de review)
Premissas: <ciclo padrão, tetos padrão, feed parcial...>
```

## 3. Diagnóstico e modo

Entrada: o diagnóstico feito nesta conversa (`analises.md`, com o modo de dados dito) ou o declarado (contexto, perguntas, previews). A estratégia não recalcula por fora; sem diagnóstico, faça o mínimo em Modo 3 (RFM nativo, automações existentes) e diga o que ficou de fora. Período: trimestre (padrão, a partir do mês seguinte) ou ano; conte as ★★★ nele.

**Operação** tem pedidos, segmentos e C. **Prontidão** (sem pedidos) não inventa receita: objetivos de integração e captura (pedidos integrados, SDK com carrinho, % de Leads com email), único segmento Lead, automações "bloqueada por dado" na ordem em que destravam, boas-vindas no canal que a base tem (21 de 23 só com telefone: WhatsApp é E1 e captura de email vira objetivo), calendário "não disponível".

Abra com 5 a 8 linhas de "onde está o dinheiro": % da receita de recompra; segmento que concentra receita e o que concentra gente; alto valor em risco; maior vazamento do funil; objeção dominante; entregabilidade (bounce acima de 2% ou reclamação acima de 0,1% muda toda a ordem).

## 4. RFM e segmentos

Só pedidos aprovados (família `PAYMENT_APPROVED`: `PAYMENT_APPROVED`, `INVOICED`, `DELIVERED`). R = dias desde o último pedido; F = pedidos distintos; M = soma de `order_total_value` (com frete). Cliente pelo email do pedido (minúsculo, sem espaços); sem email, telefone só com dígitos.

**C** = mediana, em dias, do intervalo entre pedidos consecutivos de quem tem 2+ pedidos. Com menos de 30 clientes nessa condição, use: o declarado; o padrão do tipo de operação (seção 5); 60 dias. Diga a origem (observado, declarado, padrão).

Scores 1 a 5 por quintil (R menor = 5, M maior = 5); F por faixa: 1, 2, 3 pedidos = 1, 2, 3; 4 a 5 = 4; 6+ = 5. Descrevem e montam faixas; o segmento segue as regras, nesta ordem:

| Segmento | Regra | O que o CRM faz | Frequência |
|---|---|---|---|
| Hibernando | R acima de 3 × C | uma oferta forte e única, depois sunset | 1 a 2 toques |
| Em risco | R acima de 1,5 × C e até 3 × C | "sentimos sua falta", o que mudou, prova, benefício médio com prazo | 2 a 3 toques em 30 dias, depois para |
| Campeão | R até 1,5 × C, F ≥ 3, M no top 20% | reconhecimento, acesso antecipado, avaliação, indicação | alta, quase nunca promocional |
| Fiel | R até 1,5 × C, F ≥ 2, não Campeão | cross-sell, reposição, benefícios | média |
| Novo | R até 1,5 × C, F = 1 | 2ª compra dentro de 1,5 × C: pós-compra, complemento, incentivo pequeno | alta nos primeiros 30 dias |
| Lead | cadastro sem pedido aprovado | boas-vindas e 1ª compra | — |

Cliente de 1 pedido acima de 1,5 × C é Em risco. Campeão que passa de 1,5 × C vira Em risco com `high_value_at_risk` (também M no top 20%): pouca gente, muita receita, atenção humana. Hibernando com F ≥ 3 ou M alto é `high_value` (vale em R$ em vez de %).

**RFM nativo** (filtro `rfm`, seção `customer`; correspondência aproximada; as faixas reais de cada segmento nesta loja vêm de `get_latest_rfm_analysis`, `mcp.md`):

| Segmento | Categorias nativas |
|---|---|
| Campeão | `champion`, `cantLooseThem` (se recente) |
| Fiel | `loyal`, `potentialloyalist` |
| Novo | `new`, `promising` |
| Em risco | `needsAttention`, `aboutToSleep`, `atRisk`, `cantLooseThem` |
| Hibernando | `hibernating` |

Armadilhas verificadas: no máximo 2 categorias por audiência (com 3 ou mais, `operator: "or"` e grupo OR derrubam o backend; crie audiências separadas ou use recência e frequência); valor fora da lista volta `total: 0` em silêncio; na CDP (`standard_customer_object.rfm_category_label`) e em `get_latest_rfm_analysis` a grafia muda: `potentialLoyalist`, `needAttention`, `cantLoose`. Sem pedidos, só `neverPurchased`, engajamento e CDP contam. Calculado e nativo divergem muito: o preview dimensiona a audiência, o cálculo guia a estratégia, e a divergência é dita.

```js
const cats = ["champion","loyal","potentialloyalist","new","promising","needsAttention","aboutToSleep","cantLooseThem","atRisk","hibernating"];
const out = {};
for (const c of cats) {
  const r = await tools.call_tool({ capabilityId: "preview_audience_customers", input: { source: "customers", recordsPerPage: 1,
    filters: [{ key: "rfm", operator: "and", conditions: [{ operator: "equal", value: c }] }] } });
  out[c] = r.total;
}
return out;
```

**Segmentos do usuário** ("VIP", "Inativos 180+", "Clube"): não substitua. Nome dele em tudo, com o segmento Adstart entre parênteses na primeira menção ("VIP (Campeão)"); política e automação pelo segmento mais próximo; audiência pelo filtro dele; transversal (clube, B2B, assinante) vira recorte ou supressão. Buraco nas regras dele: pergunte; até lá, vale a regra Adstart, e você diz.

## 5. Tipo de operação

Vertical decide vocabulário, datas e CDP; tipo de operação decide automações, C padrão e oferta. Leia do `contexto-da-loja` e do dado; se não decidir, pergunte de uma vez: de quanto em quanto tempo o cliente volta, se vende para empresa, se tem assinatura.

| Tipo (sinais) | C sem medida | Automações que mandam | Sai do plano | Oferta e canal |
|---|---|---|---|---|
| Reposição (intervalo curto e regular) | 45 dias | reposição por produto, 2ª compra, recorrência | novidade toda semana | kit, frete, compra programada |
| Sazonal ou coleção (receita em datas) | 90 dias | lançamento, datas, cross-sell, saldão | reposição por ciclo fixo | acesso antecipado e motivo antes de cupom |
| Durável ou ticket alto (poucos com 2+ pedidos) | 180 dias | pré-venda com atendimento humano, pós-compra (uso, instalação, garantia), acessórios, indicação | 2ª compra como prioridade; reativação por desconto de quem comprou há poucos meses | parcelamento, frete, garantia, contato pessoal |
| B2B, atacado, revenda (CNPJ) | o declarado | reposição por cliente, carteira de quem parou, tabela nova | cupom de varejo; carrinho genérico | condição comercial, vendedor; WhatsApp antes de email |
| Assinatura (intervalo fixo) | o do plano | entrada, aviso de envio ou cobrança, falha de pagamento, pausa em vez de cancelamento, upgrade | 2ª compra e reativação de ativos | benefício de permanência; assinante fora das promoções do avulso |
| Catálogo curto | medido ou declarado | 1ª compra, uso e resultado, recompra, indicação, kit | cross-sell por afinidade, vitrine | kit e quantidade antes de desconto |
| Sem entrega física | medido ou declarado | acesso e uso, agendamento, renovação | status de entrega, frete, ruptura | bônus e prazo de acesso |

O dado da loja vence o padrão. Automação que não faz sentido sai do plano com o motivo (não fica "bloqueada"). Operação mista são bases e políticas separadas, nunca um plano médio. "Não se aplica" é diferente de "não disponível".

## 6. Objetivos e metas

De 3 a 5 objetivos: KPI, baseline com origem, meta, prazo e a conta. A meta vem da receita potencial das oportunidades escolhidas; premissa de 30 dias num trimestre não se multiplica por 3 (a base não se renova nessa velocidade). Histórico do usuário substitui a premissa, e você diz que recalculou. Sem baseline: "estabelecer a linha de base até tal data". Típicos: receita atribuída ao CRM, % de receita de recompra, 2ª compra em 1,5 × C, Em risco reativados, entregabilidade, Leads com email.

Escopos: grupo, loja (receita, pedidos, ticket, conversão, MER, % de mídia, CAC de novos), canal (nomes que os dados trazem: grupos do GA4 como `Paid Social` e `Email`, `meta`, `google`, `order_origin`) e crm (receita atribuída, recompra, reativados, base com opt-in). Período `AAAA-MM`, `AAAA-Tn` ou `AAAA`; gasto de mídia é teto. A meta vem do MCP (não há capability de metas hoje; quando houver, descubra com `search`), do `contexto-da-loja` seção 7 ou da conversa, ou da própria estratégia para escopo crm; senão "sem meta definida". Nunca invente meta. Coerência, dita sem travar: soma dos canais não passa da loja; marcas × grupo com diferença acima de 2%; receita ÷ gasto = MER, senão pergunte qual manda; meta acima de 1,5× o melhor mês dos últimos 12.

## 7. Priorização

**Nota = impacto × esforço × dados** (1 a 45; empate pelo impacto).
- Impacto 1 a 5, relativo à maior oportunidade da loja: 5 = a maior; 4 = pelo menos metade; 3 = um quarto; 2 = um décimo; 1 = abaixo ou indireto. Com margem, use margem potencial (reativação com 20% de cupom em margem de 35% cai uma faixa).
- Esforço invertido: 3 = uma audiência e um template (reativação simples, cross-sell, sunset); 2 = 2 a 4 nós com espera e decisão (2ª compra, reposição, carrinho, VIP); 1 = depende de outro time (SDK, integração, estoque).
- Dados: 3 = tudo disponível; 2 = o usuário resolve em dias (lista de recompra, kit de marca, confirmar app); 1 = integração ou dado inexistente (SDK de carrinho, pedidos, GA4, consentimento).

A nota não vê: entregabilidade ruim põe limpeza e sunset primeiro; pós-compra entra sempre na primeira leva; muitos Novos recentes sobem a 2ª compra; ★★★ a menos de 45 dias permite só uma automação nova no mês; capacidade de 3 por mês (2 com time de uma pessoa), cada uma com brief, peças, revisão e 2 semanas de observação; boas-vindas sem captura começa pelo popup.

Segmentos: Novos lideram por volume e urgência (exceto ticket alto e ciclo longo); `high_value_at_risk` por receita por cliente, se houver quem mande a mensagem pessoal; Fiéis por previsibilidade (alta em consumíveis); Campeões sempre, sem desconto; Em risco médio e barato; Hibernando por último, salvo saldão em janeiro ou julho; Leads só se comparáveis aos compradores. Diga quem fica de fora.

## 8. Automações always-on

Ordem padrão (registre quando a nota mudar):
0. **Base obrigatória**, fora da nota: status de pedido (aguardando pagamento, aprovado, despachado, entregue, cancelado) e carrinho abandonado, sempre que não existirem. Já existem: diga e siga. Falta dado: topo da lista como bloqueada, com dono.
1. Pós-compra e captura (popup, opt-in).
2. 2ª compra, se a janela dos Novos estiver fechando.
3. Reativação de Em risco e resgate de alto valor.
4. Reposição e VIP.
5. Sunset (antes de tudo se a entregabilidade exigir).
6. Navegação e boas-vindas completas, com a captura rodando.

Regras comuns: uma automação promocional por cliente, nesta prioridade: carrinho, 2ª compra ou reposição, reativação, resgate, boas-vindas, VIP, sunset (status e pós-compra correm em paralelo); supressões obrigatórias em toda etapa promocional; WhatsApp e SMS só em horário comercial; reentrada após 14 dias (carrinho 7); sem email e com opt-in, WhatsApp é E1; sem contato, captura; a primeira etapa nunca tem desconto e responde a objeção dominante (exceção: o cupom que a captura prometeu vai no E1 das boas-vindas). Os tempos da tabela são o padrão de partida; o nicho e o dado da loja mudam o quando (seção 8.1). Nós e montagem: `jornadas.md`.

| Automação | Gatilho e audiência | Etapas e canal | Oferta máxima | Depende de | KPI (padrão) |
|---|---|---|---|---|---|
| Status de pedido | sem gatilho nativo: audiência por status (`orders.status` + `date inLast 2 days`), `continuous` + `newMembersOnly` | WhatsApp com opt-in e email; pagamento pendente D0 + lembrete D+1; SMS só para pendente sem WhatsApp | nenhuma; cancelado sem cupom de consolo | valores de `status` da loja; latência medida com pedido de teste; se a plataforma já envia o email (complementar, não duplicar) | contatos "cadê meu pedido" ÷ pedidos; abertura abaixo de 40% é entrega |
| Boas-vindas | Lead novo | E1 imediato: promessa, prova, 3 produtos de entrada (e o cupom, se a captura o prometeu); E2 D+2: objeção e mais vendidos; E3 D+5: incentivo com prazo de 7 dias, se a loja usa e não foi no E1 (se foi, lembrete do cupom) | 10% ou frete, opcional; máx. 3 emails em 7 dias | email ou opt-in | 1ª compra em 30 dias: 3% |
| Carrinho | trigger `cart` (1 h sem checkout) | E1 +1 h email sem cupom; E2 +24 h WhatsApp (sem: email); E3 +72 h email com objeção (sem email: SMS) | só E3: Novo e Lead frete ou 10%; Em risco 15%; Campeão e Fiel nada | SDK com carrinho | recuperação: 10% das sessões |
| Navegação | 2+ visualizações do mesmo produto ou categoria em 24 h, sem carrinho | E1 email +4 h: produto + 2 complementos; E2 opcional D+2: push (com app) ou email de prova social; nunca WhatsApp | nenhuma | `product_viewed` identificado | clique; conversão em 7 dias |
| Pós-compra | entregue (audiência de status) ou comprou + prazo de entrega (`continuous`, `newMembersOnly`) | entrega + 1: como usar; entrega + 7: avaliação e 2 complementos leves; a venda segue na 2ª compra | nenhuma, nem para Novo | afinidades; promessas da loja | avaliações; troca |
| 2ª compra | Novo | E1 em p25 (ou 0,5 × C) complemento; E2 em p50 (ou C) prova e parcelamento; E3 em 1,2 × C incentivo até 1,5 × C; E4 em 1,4 × C WhatsApp só para engajados | E3/E4: 10% ou frete | C, p25/p50, afinidades | 2ª compra em 1,5 × C: 8% |
| Reposição | Fiel (Campeão sem oferta) com produto de recompra | E1 em 0,9 × ciclo do produto (ou C); E2 em 1,1 × ciclo, push ou WhatsApp para alto valor | Fiel: frete, cashback 3 a 5%, 5% só ★★★; Campeão: brinde | lista de recompra | conversão: 10% |
| Reativação | Em risco sem alto valor | D0 email sem cupom; D+7 email + frete, prazo 7 dias; D+14 WhatsApp (ou SMS) com prazo 3 dias | 15% em E3; máx. 3 toques em 30 dias | C, recência | reativados em 30 dias: 5% |
| Resgate | `high_value_at_risk` | D0 WhatsApp pessoal sem oferta; D+5 email + benefício; D+12 WhatsApp | 15% ou frete + brinde; brinde surpresa antes | gente para responder (acima de ~200 vira template e converte como Em risco) | reativados: 15% com contato humano |
| VIP | Campeão | reconhecimento; acesso antecipado T-7 em toda ★★★ (WhatsApp 1 por data); avaliação e indicação a cada 2 pedidos | 0%: brinde, frete, acesso, atendimento prioritário | RFM atualizado; estoque reservado | uplift de gasto: 10% |
| Sunset | Hibernando (ou 3 toques de reativação sem resposta) | D0 oferta única, prazo 7 dias; D+5 só para quem abriu; 30 dias sem abrir: 1 envio/mês; 90 dias: fora das promocionais; só email | 20% uma vez ou vale em R$; nunca repetir no mês seguinte | abertura por cliente | reativados: 2%; queda de bounce e reclamação |

Status no plano: "ativar no mês X", "bloqueada por (dado e o que destrava)", "já existe na Adstart, ajustar" ou "não se aplica ao tipo (motivo)". CDP: até 3 campos no período, com momento de coleta, meta de preenchimento em 90 dias e a automação que destravam (`catalogo-e-cdp.md`).

### 8.1 Tempos das automações: padrão e ajuste ao nicho

Os tempos da tabela da seção 8 são o ponto de partida, não a regra: quem compra ração não decide como quem compra sofá. O que muda por nicho é **quando** cada toque sai; a lógica que dá qualidade ao resultado fica igual em qualquer loja.

**De onde vem cada tempo**, nesta ordem, e diga a origem no desenho e no brief ("24 h, padrão", "dia 35, p25 da loja", "entrega + 14, durável, a confirmar"):
1. O que o usuário decidiu (seção 5 do contexto ou a conversa).
2. Dado medido da loja: C e p25/p50 até a 2ª compra, prazo médio de entrega, hora de pico de compra, histórico de campanhas.
3. A linha do tipo de operação (tabela abaixo; tipo na seção 5).
4. O padrão da seção 8.

**Âncora de cada automação** (de onde a espera conta): carrinho, da hora do abandono; pós-compra, da entrega (sem status de entrega confiável, compra + prazo médio de entrega); 2ª compra e reposição, de C e dos percentis; boas-vindas, do cadastro; navegação, da visita.

**O que não muda com o nicho** (é o que segura a qualidade):
- Decisão e saída antes de cada toque: comprou, saiu; sem canal, não envia.
- Primeiro toque sem desconto (a exceção é o cupom prometido na captura, no E1 das boas-vindas).
- WhatsApp e SMS só em horário comercial.
- Orçamento de frequência da seção 9 e 24 h mínimas entre toques promocionais para a mesma pessoa.
- Mesma oferta, prazo e destino entre as peças da automação.
- Ajustar ao nicho muda o quando, não acrescenta toques: o número máximo de etapas é o da seção 8.

| Tipo de operação | Carrinho | Pós-compra | Boas-vindas | Navegação |
|---|---|---|---|---|
| Padrão | 1 h · 24 h · 72 h | entrega + 1 · entrega + 7 | D+2 · D+5 | E1 +4 h; E2 opcional D+2 |
| Reposição / ticket baixo | 30 min a 1 h · 24 h · 48 h | entrega + 1 · entrega + 5 | D+2 · D+4 | +2 a 4 h |
| Moda / sazonal | padrão | avaliação em entrega + 7 a 10 (troca de tamanho primeiro) | padrão | +4 h |
| Durável / ticket alto | 2 h · 24 a 48 h · 5 a 7 dias | entrega + 1 · entrega + 14 a 30 (uso real antes da avaliação) | D+3 · D+7 | D+1, só email |
| B2B | 4 h ou dia útil seguinte · 2 dias úteis · 5 dias úteis (com vendedor) | não se aplica | D+2 úteis · D+5 úteis | não usar |
| Assinatura | 1 h · 24 h | primeiro envio + 1 · depois do 2º ciclo | D+1 · D+3 | não se aplica |
| Sem entrega física | não se aplica | âncora no acesso: acesso + 1 · depois do primeiro uso (7 dias) | D+1 · D+4 | não se aplica |
| Catálogo curto | padrão | padrão | padrão | padrão |

**Como ajustar:**
- Dado da loja manda sobre a linha do tipo. Sem dado, use a linha do tipo e marque "(tipo de operação, a confirmar)".
- Operação mista: a linha do tipo que gera mais receita; quando uma categoria foge muito (o colchão numa loja de enxoval), ela pode ter tempos próprios numa jornada separada.
- Tempo pedido pelo usuário é aceito: confira os itens fixos acima, diga em uma linha se algum quebra (ex.: dois promocionais em 12 h) e ofereça guardar na seção 5 do contexto.
- Depois de 4 semanas rodando, o review compara o ritmo (`analises.md`, 3.7) e, se o sinal pedir, propõe um A/B de espera em vez de trocar o tempo no escuro.

## 9. Canal, frequência, datas e KPIs

**Canal**: email é a base; WhatsApp para alta intenção e alto valor (carrinho E2, resgate, acesso antecipado VIP, última chamada ★★★), 1 promocional por semana; SMS só última chamada e para quem não tem email nem WhatsApp; push só com app confirmado. Base majoritariamente só com telefone: WhatsApp vira E1 e captura de email vira objetivo. Sem opt-in confirmado, o canal sai.

**Frequência**: 2 a 3 toques promocionais por pessoa por semana somando automações e campanhas; Campeões 1; transacionais e pós-compra fora. No mesmo dia, nesta ordem: carrinho, 2ª compra/reposição, reativação, campanha de calendário, newsletter. Supressões: comprou há 7 dias, problema aberto, descadastrado, bounce, reclamação, e as da loja (atacado, troca). Grade em `calendario-e-ofertas.md`.

**Datas (esqueleto)**: meses com índice sazonal acima de 1,2, as ★★★ do período, 1 ou 2 datas não exploradas como teste; meses abaixo de 0,8 só conteúdo. Por data: segmento, ângulo, oferta. Herói em ruptura a menos de 45 dias de uma ★★★ muda herói ou ângulo.

**KPIs por segmento**: segmento · clientes · KPI · baseline · meta · premissa. Conversões padrão são meta, não teto; com C padrão, 2ª compra e reposição dependem de confirmar C. Menos de 30 clientes com 2+ pedidos: metas em faixas e captura vale tanto quanto receita. Sempre a saúde: bounce abaixo de 2%, reclamação abaixo de 0,1%, descadastro, % com email, % com opt-in de WhatsApp.

## 10. Entrega

Curta na conversa; arquivo markdown para baixar se passar de uma tela. Todo número com origem (diagnóstico, `contexto-da-loja`, "informado por você", "padrão Adstart"); sem dado, "Não disponível: motivo"; formato R$ 12.345,67, 12,3%, dd/mm/aaaa.

```
# Estratégia de CRM: <Loja> | <período> · <operação | prontidão> · aguardando aprovação
1. Onde está o dinheiro (5 a 8 linhas)
2. Objetivos: objetivo · KPI · baseline (origem) · meta · prazo · como chegamos
3. Segmentos: ordem · clientes · receita · nota · por quê; quem fica de fora
4. Automações: ficha curta + ordem de ativação (mês · até 3 · pré-requisito · dono)
5. Datas: data · peso · por que entra · segmento · ângulo · oferta · herói
6. Canal: regra + exceções com motivo
7. Frequência e supressão
8. KPIs por segmento + saúde; dados a coletar
9. Premissas (C e origem, conversões, canais, margem)
10. Aprovações: item · proposta · quem aprova · bloqueia o quê
11. Próximos passos: oferta → calendário → (após o portão 2) audiências → peças → automações → review
```

No chat: diagnóstico, objetivos e ordem de ativação, e a frase de que nada se produz antes da aprovação.

## Armadilhas

- Número sem origem: quem produz trata como verdade.
- C padrão tratado como observado.
- Reativar em massa com bounce acima de 2%: derruba também os transacionais.
- Mais de 3 automações novas por mês ou mais de 5 objetivos.
- 2ª compra como prioridade para quem vende sofá.
- "Pode fazer tudo" não pula o portão 2: não inclui margem nem cupom.
- Recalcular o que o usuário importou porque o padrão é outro.
- Dar a entender que algo foi ao ar: rascunho não é campanha ativa.
