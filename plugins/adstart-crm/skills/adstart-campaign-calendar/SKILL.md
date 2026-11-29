---
name: adstart-campaign-calendar
description: 'Monta o calendário de campanhas de CRM de uma loja cliente da Adstart para um período (mês, trimestre ou ano) cruzando o calendário varejista brasileiro com a sazonalidade própria e o estoque do dossiê (adstart-business-360) e com a estratégia (adstart-crm-strategy) - para cada data, o T-menos (aquecimento, abertura, lembrete, última chamada, pós), audiência por segmento, supressões, canal por etapa, oferta permitida e produtos-herói conferidos com estoque - respeitando o orçamento de 2 a 3 toques por pessoa por semana contando as jornadas always-on. Entrega `calendario-{loja}.md` com tabela mensal e um message brief por campanha. Use sempre que o usuário pedir calendário de campanhas, planejamento de datas, "o que mandar em novembro", "planeja a Black Friday / Dia das Mães / Natal", "quais datas aproveitar", "cronograma de disparos" ou "agenda de CRM", mesmo sem dizer "calendário". Só planeja - não cria campanha, audiência nem template e não executa nenhuma action do MCP.'
---

# Calendário de campanhas (adstart-campaign-calendar)

Um calendário de CRM bom não é a lista de feriados do varejo: é a lista de datas em que **esta loja** vende (ou deveria vender), cada uma com a sequência de envios, as audiências e as regras de oferta já decididas, de forma que quem produz as peças não precise decidir nada. A saída são dois artefatos: `calendario-<slug>.md` (visão mensal e ficha por campanha) e um `brief-<slug>-<campanha>.md` por campanha no formato de `../../shared/message-brief.md`, que é o que as skills de peça e o `adstart-journey-builder` leem.

Tudo é **planejamento**. Nenhuma action do MCP é executada; a única leitura permitida é `preview_audience_customers` (query) para conferir o tamanho de uma audiência quando o dossiê não trouxer o número ou estiver velho. Criar audiências, templates e campanhas é trabalho da camada produzir, depois da aprovação.

Insumos opcionais: `catalogo-<slug>.md` (de `adstart-catalog-intel`) fornece os produtos-herói por objetivo já cruzados com estoque; `audiencias-<slug>.md` (de `adstart-audience-explorer`) dá o tamanho real de cada audiência. Se existirem, use-os em vez de reler a seção 6 do dossiê ou estimar.

## Antes de começar

Leia uma vez por sessão (caminhos relativos a esta pasta):

- `../../shared/calendario-varejo-br.md`: datas, pesos (★★★, ★★, ★), "quem vende mais", ritmo T-menos e regras legais.
- `../../shared/formato-dossie.md`: esta skill usa as seções 6 (heróis e afinidades), 7 (sazonalidade própria), 8 (estoque), 9 (entregabilidade) e 11 (oportunidades).
- `../../shared/politica-de-oferta.md`: tetos por segmento e pressão de contato, usados quando ainda não existe `ofertas-<slug>.md`.
- `../../shared/message-brief.md`: o template de cada brief.
- `../../shared/rfm-e-segmentos.md`: para nomear audiências pelos cinco segmentos. Se o dossiê tiver a tabela "Segmentos do usuário" (loja com segmentação própria, importada por `adstart-crm-import`), valem os nomes e as regras dela: seção "Segmentos do usuário" desse arquivo. Calendário importado (`origem: importado`, de `adstart-crm-import`): complete só o que falta (fases T-menos, supressões), sem reordenar as datas nem trocar as ofertas dele.

Quando montar o T-menos, abra `references/fases-e-tminus.md`; quando checar a pressão de contato, `references/orcamento-de-frequencia.md`; na hora de escrever, `references/template-calendario.md`.

## Fluxo

### 1. Entradas e período

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Com arquivos de mais de uma loja na pasta, a loja é a do pedido ou a padrão do registro, nunca a do arquivo mais recente. Localize `dossie-<slug>.md` (obrigatório), `estrategia-<slug>.md` e `ofertas-<slug>.md` (opcionais) na pasta atual. Sem dossiê, peça `adstart-business-360`. Sem estratégia, avise que vai usar a ordem padrão de segmentos e as jornadas como "a confirmar", e registre isso nas premissas; sem política de oferta, use os tetos de `politica-de-oferta.md` e escreva "tetos padrão do plugin" em cada campanha.
2. Período: o que o usuário pedir; padrão é o trimestre seguinte. Um calendário anual sai com detalhe completo para os 3 primeiros meses e esqueleto para o resto, porque estoque e heróis mudam.
3. Vertical da loja: leia da seção 6 do dossiê (categorias) ou pergunte; é ela que decide a coluna "quem vende mais" do calendário genérico. Uma loja de moda infantil não precisa de Dia dos Namorados; uma de perfumaria vive dele.
4. Dossiê de prontidão (sem pedidos): não há calendário a montar. Entregue a lista de datas candidatas para a vertical com peso e T-menos, marque tudo como "depende de pedidos e estoque" e pare.

### 2. Selecionar as datas

Monte a lista em três passes e registre a origem de cada data:

- **Sazonalidade própria** (seção 7): meses e dias com índice > 1,2 entram com o motivo que o dossiê deu; meses com índice < 0,8 recebem só conteúdo ou saldão de estoque parado (seção 8), nunca uma ★★★ artificial.
- **Calendário genérico**: todas as ★★★ do período e as ★★ marcadas para a vertical; ★ só com gancho real de catálogo ou de posicionamento.
- **Datas não exploradas**: o dossiê (seção 7) diz quais datas fortes a loja ainda não usa. Escolha 1 ou 2 por trimestre como teste, com peso rebaixado (★★ vira T-21, audiência menor: Fiéis e Campeões, que respondem sem desconto) e uma métrica de sucesso explícita, para a loja descobrir se a data é dela antes de investir.

Depois do cruzamento, corte: duas datas promocionais para a mesma audiência com menos de 7 dias de intervalo não cabem (Black Friday é a exceção: 3 dias). Quando duas datas colidem, a de maior índice sazonal próprio fica; a outra vira conteúdo ou muda de audiência.

### 3. Montar cada campanha

Para cada data, preencha a ficha de `references/template-calendario.md` com `references/fases-e-tminus.md` ao lado:

- **Fases e T-menos** pelo peso: ★★★ começa em T-45 (aquecimento T-14, acesso antecipado T-7, abertura D, lembrete D+1 ou meio da janela, última chamada no último dia, pós D+2 a D+7); ★★ começa em T-21; ★ em T-7. Cada fase tem data concreta (`dd/mm`), horário e canal.
- **Audiência por fase**: aquecimento para engajados (abriu ou clicou nos últimos 90 dias); acesso antecipado para Campeões e Fiéis; abertura para a base ativa (sem Hibernando, salvo saldão); lembrete só para quem abriu ou clicou; última chamada só para quem não comprou. Nomeie as audiências no padrão de `../../shared/message-brief.md`, `<Loja> | <Segmento ou gatilho> | <campanha mmm/aa>`, para que `adstart-audience-builder` crie com o mesmo nome.
- **Supressões**: as obrigatórias de `politica-de-oferta.md` e as específicas: quem está em jornada de carrinho naquele dia, quem comprou na fase anterior da mesma campanha, tag `sunset`, atacado.
- **Canal por etapa**: siga a regra da estratégia; sem estratégia, email na abertura, WhatsApp no acesso antecipado VIP e na última chamada ★★★ (1 por semana por pessoa), SMS só para quem não tem email nem WhatsApp, push como reforço se houver app.
- **Oferta permitida**: por segmento, de `ofertas-<slug>.md` ou dos tetos padrão; campanha com cupom só se a estratégia ou o usuário aprovou; acesso antecipado e brinde para Campeões em vez de desconto; preço de referência dos 30 dias anteriores anotado para datas com desconto.
- **Produtos-herói**: da seção 6 (top por receita, por pedidos, pares de maior lift) cruzados com a seção 8: fora da lista quem está em ruptura; itens parados viram heróis de saldão em janeiro e julho. Até 4 por campanha, com ids do feed. Herói sem estoque confirmado leva a marca "conferir estoque em T-7" na ficha.

### 4. Orçamento de frequência

Antes de fechar, rode a grade semanal de `references/orcamento-de-frequencia.md`: para cada segmento e semana, some os toques esperados das jornadas always-on ativas (estratégia, seção 4) com os das campanhas do calendário. Limite: 2 a 3 toques promocionais por pessoa por semana (premissa do plugin), 1 para Campeões, 1 WhatsApp promocional por semana. Onde estourar, resolva nesta ordem: tire a campanha de menor índice sazonal para aquele segmento, funda duas campanhas em uma, mova para a semana seguinte, ou reduza a campanha a um único envio. Registre cada ajuste; é a parte do calendário que o usuário mais questiona.

### 5. Escrever o calendário e os briefs

1. `calendario-<slug>.md`: tabela mensal (uma linha por envio: data, campanha, fase, segmento, canal, oferta, herói, supressões), uma ficha por campanha e a seção "Datas que a loja não explora" com a recomendação de teste. Siga `references/template-calendario.md`.
2. Um `brief-<slug>-<campanha>.md` por campanha, no template de `message-brief.md`, preenchendo o que é da camada decidir: objetivo com métrica, segmento e audiência com tamanho (do dossiê ou do preview), supressões, oferta (teto, prazo, regras; "aprovado por: pendente" até o usuário aprovar), produtos-herói com ids, mix de canal por etapa com datas reais, UTM e data do review. Deixe "Mensagem central" e "Tom por canal" com o que o dossiê dá (promessa, objeção, prova) e marque o resto para a primeira skill de peça preencher.
3. Mostre no chat a tabela do primeiro mês, a lista de campanhas com oferta e as pendências. Próximos passos: `adstart-offer-policy` se não houver política de oferta; após aprovação, `adstart-audience-builder` e as skills de peça a partir dos briefs.

## Armadilhas

- Programar pela data do varejo e não pela da loja: um índice de 0,7 em março diz que o Dia do Consumidor não é desta loja; teste com audiência pequena, não com a base inteira.
- Herói em ruptura (seção 8): a campanha vende o que não tem, o atendimento recebe a reclamação e a base de conhecimento "Problema com o pedido" cresce. Troque o herói ou mude o ângulo.
- Esquecer os fluxos no orçamento: Novos nos primeiros 30 dias já recebem 2ª compra; Em risco já recebe reativação. Uma ★★★ em cima disso passa de 3 toques na semana.
- Última chamada para quem já comprou: a supressão "comprou na fase anterior" é a mais esquecida e a que mais gera descadastro.
- Entrega: cutoff de Correios por região (em geral 15 a 18/12; antes para Norte e Nordeste) e prazo da loja (seção 10) definem a última data útil de Natal e Páscoa; depois do cutoff, vale-presente.
- Jogos do Brasil na Copa (11/06 a 19/07/2026), 25/12 e fim de mês: não dispare promoção. 5º dia útil e 13º: dispare.
- Preço de referência: desconto anunciado só sobre o menor preço dos 30 dias anteriores; anote a data a partir da qual o preço não pode subir.
- Calendário sem estratégia: dá para montar, mas as audiências e o mix de canal ficam como "a confirmar" e o usuário precisa saber disso no chat, não só nas premissas.

## Arquivos

- `references/fases-e-tminus.md`: fases por peso de data, audiência, canal e oferta por fase, horários, cutoffs e um exemplo completo (Black Friday 2026).
- `references/orcamento-de-frequencia.md`: grade semanal por segmento, toques típicos de cada jornada e regras de resolução de conflito.
- `references/template-calendario.md`: template de `calendario-<slug>.md` e o mapa de preenchimento do brief.
- `evals/evals.json`: prompts de teste.
