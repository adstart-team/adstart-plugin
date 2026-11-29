# Conceitos: o método do líder de performance, em linguagem simples

Este arquivo tem duas funções: dar ao modelo o método (como um Líder de Performance pensa) e dar a frase simples que o relatório deve usar quando o conceito aparece. Regra do relatório: todo termo técnico vem com a explicação entre parênteses na primeira vez, e depois pode ser usado sozinho.

## Sumário

1. Árvore de receita
2. Ponte de receita (de onde veio a variação)
3. Teoria das Restrições em 5 passos
4. Ganho (throughput): receita menos custo variável
5. ROAS médio, ROAS marginal, MER e ponto de equilíbrio
6. CAC, LTV e novos vs recorrentes
7. Sinal vs ruído
8. Comparação justa (período, calendário, maturidade)
9. Indicadores que avisam antes e os que confirmam depois
10. Concentração (Pareto) e risco
11. Desconto: comprar receita
12. Glossário: como dizer cada coisa

## 1. Árvore de receita

A receita de uma loja online é um produto de três fatores:

**Receita = Sessões × Taxa de conversão × Ticket médio**

Cada fator abre em galhos menores, e é nos galhos que a ação acontece:

- **Sessões** (visitas) por canal: mídia paga (Meta, Google), busca orgânica (SEO), direto, email/CRM, redes sociais, marketplaces, indicação.
- **Taxa de conversão** (visitas que viram pedido pago) é uma corrente de etapas: viu produto → colocou no carrinho → iniciou checkout → fechou pedido → **pagamento aprovado**. A última etapa costuma ser esquecida e é onde o boleto não pago e o cartão recusado moram.
- **Ticket médio** (valor por pedido) = itens por pedido × preço médio, mais frete cobrado, menos desconto.
- Embaixo da receita bruta ainda vêm **cancelamentos e devoluções**, e ao lado dela o **custo de mídia**: receita bonita com mídia cara não é performance.

Quando falta GA4 ou navegação, a árvore encolhe para **Receita = Pedidos × Ticket**, e Pedidos abre em novos vs recorrentes e em site vs marketplace. Diga no relatório qual árvore foi usada.

Frase para o relatório: "Pense na receita como três engrenagens: quantas pessoas entram, quantas compram e quanto cada uma gasta. Quando a receita muda, uma dessas três mudou mais que as outras."

## 2. Ponte de receita

A ponte responde "a receita variou X; quanto disso veio de cada engrenagem?". O script usa a decomposição log-média (a soma das partes fecha exatamente na variação total). O leitor não precisa saber disso: ele precisa de uma frase e de uma tabela de 3 a 5 linhas.

Como escrever: "A receita caiu R$ 118 mil em setembro. Desses, R$ 141 mil se explicam por menos visitas vindas de mídia paga, o ticket médio maior devolveu R$ 31 mil, e a conversão um pouco pior tirou mais R$ 8 mil." Sempre o total primeiro, depois a maior parte, depois o resto.

Quando um fator sobe e outro cai, a ponte mostra o que a média esconde: ticket maior com menos pedidos costuma ser mix de produto (vendeu menos itens baratos), não melhora de vendas.

## 3. Teoria das Restrições em 5 passos

A Teoria das Restrições (Goldratt) diz que todo sistema tem, em cada momento, **uma** restrição que limita o resultado inteiro, e que melhorar qualquer outra coisa antes dela é desperdício. Para a loja: a receita é limitada pelo elo mais fraco da corrente visitas → interesse → carrinho → checkout → pagamento → entrega, ou por algo fora da corrente que a sufoca (estoque do produto que vende, verba de mídia, capacidade de atendimento).

Os 5 passos, com o que significam na loja:

| Passo | O que é | Na loja |
|---|---|---|
| 1. Identificar | achar o elo mais fraco agora | a etapa (ou o recurso) cuja recuperação ao melhor patamar conhecido devolve mais receita; o script ranqueia, você confirma |
| 2. Explorar | tirar o máximo do elo fraco **sem gastar** | checkout quebrado: corrigir o erro; cartão recusado: ativar retentativa e Pix como alternativa; ruptura: repor o SKU e tirar os anúncios dele do ar; verba: mover dinheiro das campanhas ruins para as boas |
| 3. Subordinar | o resto da operação para de empurrar contra a restrição | não aumentar tráfego enquanto o checkout está quebrado; não promover produto sem estoque; não disparar campanha de CRM para a página com erro |
| 4. Elevar | investir para ampliar a restrição | novo gateway ou antifraude; mais estoque do herói; mais verba quando o ROAS marginal permite; dev para a página de produto |
| 5. Voltar ao 1 | quando a restrição some, outra aparece | marcar quando re-diagnosticar (próximo review) e qual indicador avisa que a restrição mudou |

Como identificar com rigor (passo 1): para cada alavanca da árvore, calcule "quanto a receita do período recuperaria se esta alavanca voltasse ao melhor patamar conhecido (período anterior, ano anterior ou p50 do benchmark), mantendo todo o resto igual". A alavanca com maior receita recuperável é a **candidata**. Confirme com três testes: o momento bate no dia a dia? outros sinais concordam? consertar isso muda a receita mais do que qualquer outra ação? Falhou em dois testes, passe para a segunda da lista.

Restrições comuns no e-commerce brasileiro e o sinal de cada uma:

| Restrição | Sinal nos dados | Explorar (sem gastar) | Subordinar | Elevar |
|---|---|---|---|---|
| Tráfego qualificado | sessões caíram, conversão estável, CPM subiu | realocar verba para campanhas com ROAS acima do ponto de equilíbrio; criativos novos nos conjuntos que já funcionam | não mexer no site enquanto mede | verba, novos canais, SEO |
| Checkout / pagamento | carrinho→checkout ou checkout→pedido caiu; pendentes e cancelados subiram num método | corrigir erro; retentativa de cartão; Pix na tela de recusa; lembrete de boleto | **congelar aumento de mídia** | gateway, antifraude, parcelamento |
| Ruptura do produto-herói | top produto sem saldo; PDP com visitas e sem carrinho | repor; substituto na PDP; pausar anúncios do SKU | não promover o que falta | compra programada, estoque de segurança |
| Ticket / mix | pedidos estáveis, ticket caiu | kit, frete grátis acima de X, cross-sell no carrinho | não dar desconto raso | catálogo de maior valor |
| Base / recompra | receita de recorrentes caiu, CRM sem jornadas básicas | ligar boas-vindas, carrinho, pós-compra | — | programa de fidelidade |
| Oferta / preço | conversão caiu em todos os canais ao mesmo tempo, sem erro técnico | conferir preço vs concorrência, frete, prazo | — | política de preço |

Frase para o relatório: "Uma corrente só é tão forte quanto o elo mais fraco. Hoje o elo mais fraco da loja é <X>. Tudo que fizermos em outro lugar antes de resolver isso rende pouco; por isso o plano começa por ele."

## 4. Ganho: receita menos custo variável

Receita não é lucro. O que sobra para a loja em cada pedido é o **ganho** (receita − custo do produto − mídia − taxas de pagamento − frete absorvido). Priorize ações pelo ganho, não pela receita: uma campanha com ROAS 3 e margem bruta de 30% **perde dinheiro**; um ajuste de frete que tira 2 pontos do custo vale mais do que parece. Sem margem informada, use a premissa padrão (40%) e diga isso ao lado do número.

Frase: "Olhamos o que sobra, não só o que entra."

## 5. ROAS médio, ROAS marginal, MER e ponto de equilíbrio

- **ROAS** (retorno sobre o gasto em anúncios) = receita atribuída pela plataforma ÷ gasto. É a versão da plataforma: Meta e Google contam cada um a sua, e as duas somadas passam da receita real.
- **MER** (eficiência de mídia, ou ROAS global) = receita total da loja ÷ gasto total de mídia. É a verdade da loja; o benchmark da Adstart chama de `ADSTART_ECOM_GLOBAL_ROAS`. Use o MER para decidir; use o ROAS da plataforma para comparar campanhas entre si.
- **Ponto de equilíbrio** do ROAS = 1 ÷ margem bruta. Margem de 40% → ROAS mínimo 2,5 para não perder dinheiro; saudável é 1,5× isso (3,75) para sobrar para o fixo.
- **ROAS marginal**: o que o **último** real investido trouxe. Quando a verba sobe, o ROAS marginal cai (os melhores públicos esgotam). Compare semanas com verba diferente ou campanhas: se a semana com +30% de verba trouxe +5% de receita, o marginal está perto de 0,2× o médio. Só recomende aumentar verba quando o marginal ainda está acima do ponto de equilíbrio.
- **% de mídia** = gasto ÷ receita (benchmark `ADSTART_ECOM_MEDIA_PERCENTAGE`; p50 do setor informática em 2026 ≈ 14%).

Frase: "A plataforma diz quanto ela acha que trouxe; a conta que importa é quanto a loja vendeu dividido por tudo que gastou em anúncio."

## 6. CAC, LTV e novos vs recorrentes

- **CAC** (custo para conquistar um cliente novo) = gasto de mídia ÷ clientes novos no período. O benchmark traz `CAC_NEW_CUSTOMERS` e `CAC_TOTAL_CUSTOMERS` (gasto ÷ todos os compradores).
- **LTV** (quanto um cliente gasta ao longo do tempo) vem do dossiê (`adstart-business-360`). LTV ÷ CAC abaixo de 3 pede cuidado; **payback** (meses até o cliente devolver o CAC) acima de 6 pede caixa.
- Separe sempre **novos** (primeiro pedido na história da loja) de **recorrentes**: receita que sobe só com recorrentes esconde aquisição parada; receita que sobe só com novos a CAC alto é crescimento comprado.

## 7. Sinal vs ruído

Com poucos pedidos, a variação normal do acaso é grande. Regra de bolso para contagens (pedidos, compras, cliques): a diferença entre dois períodos é **ruído** quando é menor que 2 × √(A + B). Com 40 e 52 pedidos: 2 × √92 ≈ 19; a diferença de 12 é ruído. Para taxas (conversão, aprovação), o script usa o teste de duas proporções (p < 0,05). Variação marcada como ruído não vira conclusão nem ação; vira "acompanhar".

Frase: "Com esse volume, uma diferença de até N é acaso; não dá para dizer que mudou."

## 8. Comparação justa

- **Mesmo número de dias** e composição parecida de dias da semana (um mês com 5 sábados vende mais que um com 4). Em meses, compare também a média por dia.
- **Calendário**: Black Friday, Dia das Mães, Semana do Consumidor, feriados prolongados e as próprias promoções da loja distorcem; marque-as em A e em B (`../../shared/calendario-varejo-br.md`). A comparação com o **ano anterior** é a única que desconta a sazonalidade; use quando houver 13 meses de histórico.
- **Maturidade**: pedidos dos últimos 2 dias ainda podem estar pendentes; devoluções levam até 30 dias; atribuição de mídia por 7 dias de clique muda até uma semana depois. Diga quando o período está "verde".
- **Mudança de medição**: troca de tag, de plataforma ou de SDK muda os números sem mudar a loja. Pergunte ao usuário.

## 9. Indicadores que avisam antes e os que confirmam depois

CPM, CPC e CTR da mídia, sessões por canal, taxa de checkout e taxa de aprovação **avisam antes** (mudam no dia). Receita, ticket e devolução **confirmam depois**. O ritual semanal acompanha os que avisam; o review mensal fecha com os que confirmam.

## 10. Concentração (Pareto) e risco

Se 20% dos produtos (ou 2 campanhas, ou 1 canal) fazem 80% da receita, a loja é frágil: a ruptura de um SKU ou a pausa de uma campanha derruba o mês. Meça a concentração (share do top 10 produtos, do top canal, da top campanha) e trate ruptura do herói como alerta vermelho.

## 11. Desconto: comprar receita

Desconto médio por pedido subindo junto com a receita é receita comprada: o ganho pode ter caído. Compare desconto ÷ receita bruta entre A e B e, com margem informada, calcule o que o desconto custou em ganho. `../../shared/politica-de-oferta.md` tem os tetos por segmento.

## 12. Glossário: como dizer cada coisa

| Termo | Como dizer na primeira vez |
|---|---|
| Sessão | visita ao site |
| Taxa de conversão | de cada 100 visitas, quantas viram pedido |
| Ticket médio | valor médio por pedido |
| Funil | o caminho da visita até o pagamento, etapa por etapa |
| CRO | melhorar a loja para converter mais visitas sem comprar mais tráfego |
| SEO | aparecer no Google sem pagar |
| ROAS | quanto voltou em venda para cada R$ 1 de anúncio |
| MER | venda total ÷ gasto total em anúncio |
| CAC | quanto custa trazer um cliente novo |
| CPM / CPC / CTR | preço de mil exibições / preço do clique / % de quem viu e clicou |
| Aprovação de pagamento | de cada 100 pedidos fechados, quantos foram pagos |
| Ruptura | produto sem estoque |
| Restrição | o elo mais fraco, o que limita a receita hoje |
| Ponte de receita | de onde veio a diferença de receita |
| Ruído | diferença pequena demais para ser real com esse volume |
| YoY / MoM | comparado ao mesmo período do ano passado / ao período anterior |
| Benchmark | o que lojas parecidas do setor fazem (p50 = metade das lojas, p75 = as 25% melhores) |
