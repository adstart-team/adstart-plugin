# Priorização: impacto × esforço × dependências de dado

A estratégia precisa de uma ordem, e a ordem precisa de um motivo que o usuário consiga discutir. Este método dá uma nota a cada candidato (segmento, jornada ou campanha) com três fatores que o dossiê já informa. A nota serve para ordenar e para explicar; não substitui o julgamento descrito em "Ajustes" abaixo.

## Os três fatores

**Impacto estimado (1 a 5)**: a receita potencial da seção 11 do dossiê, em faixas relativas à maior oportunidade da própria loja. 5 = a maior; 4 = pelo menos metade dela; 3 = pelo menos um quarto; 2 = pelo menos um décimo; 1 = abaixo disso ou sem estimativa (efeito indireto, como responder objeção). Usar faixas relativas evita que uma loja pequena tenha tudo com nota 1 e uma grande tudo com nota 5. Se o usuário informou margem, use margem potencial em vez de receita: uma reativação com 20% de cupom em margem de 35% cai uma faixa.

**Esforço (1 a 3, invertido)**: 3 = baixo (uma audiência e um template: reativação simples, cross-sell, sunset); 2 = médio (jornada de 2 a 4 nós com espera e decisão: 2ª compra, reposição, carrinho, VIP); 1 = alto (depende de outro time: SDK, integração de pedidos, categorias, estoque). As definições são as de `../../adstart-business-360/references/oportunidades.md`, para que a estratégia e o dossiê falem a mesma língua.

**Dependências de dado (1 a 3)**: 3 = tudo que a jornada precisa está no dossiê com status ok (C observado, afinidades, email da base, status de pedido); 2 = falta um dado que o usuário resolve sozinho em dias (lista de produtos de recompra, `categories.csv`, kit de marca, confirmar que existe app); 1 = depende de integração ou de dado que não existe (SDK de carrinho, pedidos, GA4, consentimento). A tabela-resumo de `jornadas-always-on.md` lista o dado que destrava cada jornada.

**Nota = impacto × esforço × dependências** (1 a 45). Ordene por nota; empates se resolvem pelo impacto.

## Exemplo de tabela

| Candidato | Impacto (R$ seção 11) | Esforço | Dados | Nota | Comentário |
|---|---|---|---|---|---|
| 2ª compra para Novos | 5 (maior oportunidade) | 2 | 3 | 30 | C observado; afinidades ok |
| Reativação Em risco | 4 | 3 | 3 | 36 | sobe por ser barata; checar bounce antes |
| Resgate alto valor | 3 | 3 | 2 | 18 | precisa de quem mande WhatsApp pessoal |
| Carrinho abandonado | 4 | 2 | 1 | 8 | SDK não captura carrinho: bloqueada |
| VIP Campeões | 2 | 2 | 2 | 8 | pequena em R$, mas protege a receita que já existe |
| Sunset Hibernando | 1 | 3 | 3 | 9 | nota baixa, mas vai antes da reativação se bounce > 2% |

Os números acima são ilustrativos; na estratégia, cada linha cita a seção 11 do dossiê.

## Ajustes que a nota não vê

1. **Entregabilidade manda**: bounce > 2% ou reclamação > 0,1% nas campanhas recentes (seção 9) coloca limpeza e sunset em primeiro lugar, qualquer que seja a nota. Reativar em massa uma base suja derruba a entrega dos emails transacionais também.
2. **Fundamentos antes de aquisição de receita**: status de pedido e carrinho são base obrigatória (acima); pós-compra (nota baixa em R$, porque é "receita que já existe") entra sempre na primeira leva, porque protege a 2ª compra e reduz troca; é a jornada mais barata por cliente impactado.
3. **Janela fechando**: Novos perdem a janela de 2ª compra em 1,5 × C. Se a seção 4 mostra muitos Novos recentes, a jornada de 2ª compra sobe para a primeira leva mesmo com esforço médio.
4. **Calendário**: uma data ★★★ a menos de 45 dias ocupa o time (T-45 a D+7). Não lance mais de uma jornada nova no mês de uma data ★★★.
5. **Capacidade**: no máximo 3 jornadas novas por mês (premissa do plugin: cada uma exige brief, peças, revisão e 2 semanas de observação antes de mexer na próxima). Com time de uma pessoa, 2.
6. **Dependência em cadeia**: boas-vindas sem captura de email é um popup, não uma jornada; o popup vai primeiro. Reposição sem produtos de recompra identificados começa pelo pedido ao usuário dessa lista.

## Ordem padrão de ativação (quando a nota empata ou o dossiê é raso)

0. **Base obrigatória, fora da nota**: status de pedido (aguardando pagamento, aprovado, despachado, entregue, cancelado) e carrinho abandonado. Se a seção 9 do dossiê (ou `list_message_campaigns`) mostra que não existem, a estratégia as propõe primeiro, sempre; são a demanda mais quente e o que mais reduz atendimento. Dependência de dado (SDK sem carrinho, pedidos sem status, plataforma que já envia os transacionais) vira pendência com dono, não motivo para tirar da lista.
1. Pós-compra (conteúdo + cross-sell) e captura de contato (popup, opt-in).
2. (carrinho já está na base) 2ª compra para Novos, se a janela estiver fechando; senão segue a ordem abaixo.
4. Reativação de Em risco e Resgate de alto valor (juntas: mesma lógica, canais diferentes).
5. Reposição para Fiéis e VIP para Campeões.
6. Sunset de Hibernando (ou antes de tudo, se a entregabilidade exigir).
7. Navegação abandonada e boas-vindas completas (depois que a captura estiver rodando).

Essa ordem reflete onde está a demanda já existente (quem acabou de comprar, quem está com carrinho aberto) antes de gastar em quem foi embora. Registre na estratégia quando a nota ou os ajustes mudarem essa ordem, e por quê.

## Segmentos prioritários: como ler a seção 4

- Novos: volume e urgência. Prioridade alta quase sempre; a exceção é loja de ticket alto e ciclo longo (móveis), em que a 2ª compra não é o jogo e o pós-compra + indicação é.
- `high_value_at_risk`: pouca gente, muita receita por cliente; prioridade alta se houver quem mande a mensagem pessoal.
- Fiéis: previsibilidade; prioridade alta em consumíveis e no que o cliente troca com o tempo (roupa infantil, refil, filtro), média em duráveis.
- Campeões: sempre dentro, nunca como fonte de desconto; a meta é uplift e proteção.
- Em risco (sem alto valor): prioridade média; barata de executar.
- Hibernando: última, salvo saldão de estoque parado (seção 8) em janeiro ou julho, quando a oferta forte tem motivo.
- Leads: dependem da captura; prioridade alta só quando a seção 4 mostra Leads em número comparável aos compradores.
