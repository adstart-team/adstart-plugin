---
name: adstart-crm-strategy
description: 'Escreve a estratégia de CRM de uma loja cliente da Adstart para um período (trimestre ou ano) a partir do dossiê gerado por adstart-business-360 - objetivos com meta numérica e baseline, segmentos prioritários e o porquê, jornadas always-on a ligar em ordem de ativação (status de pedido e carrinho abandonado primeiro, depois boas-vindas, pós-compra, 2ª compra, reativação, VIP, sunset), mix de canal por etapa (email, WhatsApp, SMS, push), regras de frequência e supressão, KPIs por segmento, premissas e o que o usuário precisa aprovar - e entrega `estrategia-{loja}.md`. Use sempre que o usuário pedir plano ou estratégia de CRM, planejamento do trimestre ou do ano, "o que ligar primeiro", "quais jornadas montar", "como organizar o CRM", "plano de retenção, recompra ou reativação", "metas de CRM" ou "monta o plano a partir do dossiê", mesmo que não diga "estratégia". Só planeja - não cria audiência, campanha nem template e não executa nenhuma action do MCP.'
---

# Estratégia de CRM do período (adstart-crm-strategy)

Esta skill faz o que um gestor sênior de CRM faz depois de ler o diagnóstico: decide onde o CRM vai ganhar dinheiro no período, em que ordem e com que regras, e escreve isso num documento que o resto do time consegue executar sem perguntar de novo. A saída, `estrategia-<slug>.md`, é a entrada de `adstart-campaign-calendar`, `adstart-offer-policy` e `adstart-audience-builder`. Uma estratégia boa é específica para esta loja (seu ciclo de recompra, seus segmentos, seu estoque, sua sazonalidade); uma lista genérica de "ligar boas-vindas e carrinho" não serve a ninguém.

Tudo aqui é **decisão em papel**. Nenhuma action do MCP (`create_*`, `update_*`, `delete_*`) é executada, mesmo que o usuário peça "já cria a audiência": anote como próximo passo e aponte a skill certa. A única leitura do MCP permitida é `preview_audience_customers` (query), para conferir o tamanho de uma audiência quando o dossiê estiver velho ou o usuário quiser o número da plataforma.

Insumos opcionais: `audiencias-<slug>.md`, `catalogo-<slug>.md` e `voz-do-cliente-<slug>.md` (camada 1) refinam o dossiê quando existem; a estratégia funciona só com o dossiê, mas fica mais precisa com eles.

## Antes de começar

Leia uma vez por sessão (caminhos relativos a esta pasta):

- `../../shared/formato-dossie.md`: onde cada dado mora no dossiê (esta skill usa as seções 1, 3, 4, 5, 7, 8, 9, 10 e 11).
- `../../shared/rfm-e-segmentos.md`: a definição dos cinco segmentos, o ciclo C e o que cada segmento quer ouvir. Se o dossiê tiver a tabela "Segmentos do usuário" (loja com segmentação própria, importada por `adstart-crm-import`), valem os nomes e as regras dela: seção "Segmentos do usuário" desse arquivo. Estratégia importada na pasta (`origem: importado`): não a reescreva; se o usuário pedir para completar, acrescente o que falta marcado "(completado em dd/mm)" e deixe o resto como está. Dossiê declarado: siga com as premissas declaradas e diga em uma linha o que o cálculo acrescentaria.
- `../../shared/politica-de-oferta.md`: tetos de oferta e pressão de contato, que entram como regras da estratégia.
- `../../shared/calendario-varejo-br.md`: para o esqueleto das campanhas de calendário.
- `../../shared/message-brief.md`: o formato que o calendário vai preencher; a estratégia decide o mix de canal que ele usa.

Quando chegar na escolha das jornadas, abra `references/jornadas-always-on.md`; na ordem de ativação, `references/priorizacao.md`; na hora de escrever, `references/template-estrategia.md`.

## Fluxo

### 1. Dossiê, período e modo

1. Resolva a loja como em `../../shared/lojas.md`: registro `adstart-lojas.md` da pasta de trabalho; sem registro, `list_businesses` do MCP da Adstart e o usuário escolhe em qual ou quais lojas atua. Com arquivos de mais de uma loja na pasta, a loja é a do pedido ou a padrão do registro, nunca a do arquivo mais recente. Localize `dossie-<slug>.md` na pasta atual. Sem dossiê, peça para rodar `adstart-business-360` primeiro; a estratégia não recalcula nada por fora, porque o dossiê é a única fonte de verdade da sessão. Se o dossiê tiver mais de 30 dias, avise e pergunte se o usuário quer atualizar antes.
2. Defina o período com o usuário: trimestre (padrão, começando no mês seguinte) ou ano. Leia a data de referência do dossiê e conte quantas datas ★★★ caem no período.
3. Identifique o modo: **operação** (dossiê com pedidos, segmentos e ciclo C) ou **prontidão** (sem pedidos: loja recém-conectada ou conta de teste). Leia também o tipo de operação na seção 3 do dossiê (`../../shared/tipos-de-operacao.md`): ele decide quais jornadas entram no plano e quais saem, com o motivo escrito. Em prontidão, siga a seção "Quando o dossiê é de prontidão" abaixo; os passos 3 a 9 mudam de natureza.

### 2. Diagnóstico: onde está o dinheiro

Antes de qualquer objetivo, escreva 5 a 8 linhas que respondem: qual % da receita vem de recompra (seção 3), qual segmento concentra receita e qual concentra gente (seção 4), quantos clientes de alto valor estão em risco, qual o maior vazamento do funil (seção 9), qual a objeção dominante (seção 10) e se a entregabilidade permite enviar em volume (bounce > 2% ou reclamação > 0,1% muda toda a ordem). Esse parágrafo é o que justifica as escolhas seguintes; sem ele a estratégia parece arbitrária.

### 3. Objetivos com meta numérica

De 3 a 5 objetivos, nunca mais. Cada um tem KPI, baseline do dossiê (com a seção de origem), meta, prazo e a conta que liga os dois. A meta vem da receita potencial da seção 11 (que já é conservadora) somada para as oportunidades que a estratégia escolheu executar; se a premissa da oportunidade fala em 30 dias e o período é um trimestre, não multiplique por 3, porque a base não se renova nessa velocidade. Quando o usuário trouxer histórico ("a reativação de maio converteu 3,2%"), recalcule com o número dele e diga que recalculou. Sem baseline (dossiê diz "Não disponível"), o objetivo vira "estabelecer a linha de base até <data>", não um número inventado. Objetivos típicos: receita atribuída ao CRM, % de receita de recompra, taxa de 2ª compra dentro de 1,5 × C, clientes Em risco reativados, entregabilidade (bounce < 2%, reclamação < 0,1%), leads com email capturados.

### 4. Segmentos prioritários

Ordene os segmentos pelo método de `references/priorizacao.md` (impacto estimado × esforço × dependências de dado) e explique a ordem em uma frase por segmento, com os números da seção 4. Na maioria das lojas, Novos lideram por volume e por urgência (a janela da 2ª compra fecha em 1,5 × C), `high_value_at_risk` lidera por receita por cliente, Fiéis por previsibilidade (reposição no ciclo) e Hibernando fica por último, porque reativar em massa uma base que não abre email derruba a entregabilidade de todo o resto. Campeões entram sempre, mas com pouca gente e sem desconto. Diga também quem fica de fora neste período e por quê.

### 4b. Dados a coletar (CDP)

Leia a seção 13 do dossiê e a seção da vertical em `../../shared/cdp-por-vertical.md`. Escolha no máximo 3 campos ★ para o período, cada um com o momento de coleta, a meta de preenchimento em 90 dias e a jornada ou audiência que ele destrava (reposição por consumo, troca de fase, data pessoal, compatibilidade, personalização pelo nome). Vai para a seção 8b do template; jornadas que dependem do campo entram na seção 4 como "bloqueada por dado" com a meta como destrava. O desenho do modelo (entidades, formulários, privacidade) é de `adstart-cdp-model`; aqui só a decisão de quais dados valem o período.

### 5. Jornadas always-on e ordem de ativação

Comece pela **base obrigatória**: status de pedido (aguardando pagamento, aprovado, despachado, entregue, cancelado) e carrinho abandonado entram na estratégia sempre que a seção 9 do dossiê mostrar que não existem na Adstart, antes de qualquer outra e fora da nota de priorização; se a loja já tem, diga que tem e passe adiante; se falta dado (SDK sem carrinho, pedidos sem status), entram como "bloqueada por <dado>" no topo da lista. Depois escolha as demais jornadas da biblioteca em `references/jornadas-always-on.md` (boas-vindas, navegação, pós-compra, 2ª compra, reposição, reativação, resgate de alto valor, VIP, sunset) e, para cada uma, copie para a estratégia: gatilho, etapas com timing e canal, condição de saída, oferta permitida por segmento, dependência de dado e KPI. Ajuste os timings ao C e às janelas p25/p50/p75 da seção 5; os valores da biblioteca são padrão e dizem isso. Jornadas cuja dependência de dado não existe no dossiê (carrinho sem SDK, reposição sem produtos de recompra identificados, boas-vindas sem email) entram na lista com status "bloqueada por <dado>" e o que destrava. A ordem de ativação sai de `references/priorizacao.md`, com no máximo 3 jornadas novas por mês, porque cada uma precisa de brief, peças, revisão e duas semanas de observação antes da próxima.

### 6. Campanhas de calendário (esqueleto)

Liste só as datas que a estratégia decidiu trabalhar: os meses com índice > 1,2 na seção 7, as datas ★★★ do período, as datas fortes do varejo que o dossiê diz que a loja ainda não explora (uma ou duas, como teste) e nada em meses com índice < 0,8 além de conteúdo. Para cada data: segmento-alvo, ângulo e oferta permitida. O T-menos, as audiências e os briefs ficam para `adstart-campaign-calendar`; aqui a decisão é "quais datas e para quem".

### 7. Mix de canal por etapa

Decida o canal por etapa de cada jornada e campanha e registre a regra na estratégia, porque o `adstart-journey-builder` monta o grafo a partir dela. Padrão do plugin: **email** é o canal base (barato, mensurável, suporta vitrine); **WhatsApp** para alta intenção e alto valor (carrinho E2, resgate de alto valor, acesso antecipado VIP, última chamada ★★★), limitado a 1 promocional por semana porque tem custo por mensagem e risco de bloqueio; **SMS** só como última chamada e para quem não tem email nem WhatsApp; **push** como reforço para quem tem o app, e só se o dossiê ou o usuário confirmar que existe app. Inverta o padrão quando a base mandar: se a seção 4 mostra que a maioria só tem telefone, WhatsApp vira E1 e a captura de email vira objetivo.

### 8. Frequência e supressão

Fixe o orçamento de contato por pessoa: 2 a 3 toques promocionais por semana contando jornadas e campanhas (premissa do plugin, de `politica-de-oferta.md`), 1 por semana para Campeões, e transacionais e pós-compra fora da conta. Defina a prioridade quando dois envios disputam o mesmo dia: carrinho > 2ª compra/reposição > reativação > campanha de calendário > newsletter; quem está numa jornada de carrinho não recebe campanha de calendário naquele dia. Copie as supressões obrigatórias (comprou há 7 dias, pedido com problema aberto, descadastrado, bounce, reclamação) e acrescente as da loja (atacado CNPJ, cliente em troca). Diga quando o sunset corta promocionais (90 dias sem abrir, premissa do plugin).

### 9. KPIs e metas por segmento

Uma tabela: segmento · clientes (seção 4) · KPI principal · baseline · meta no período · premissa. Use as conversões da seção 11 (ou o histórico do usuário) como meta, não como teto; se o dossiê usou C padrão de 60 dias, diga que as metas de 2ª compra e reposição dependem de confirmar C. Inclua os KPIs de saúde (bounce, reclamação, descadastro, % da base com email) porque uma estratégia que só mede receita descobre tarde que queimou a base.

### 10. Premissas e aprovações

Liste tudo que foi assumido (C, conversões, fator do período, canais disponíveis, margem ausente) e tudo que o usuário precisa aprovar antes de produzir: tetos de oferta e cupom de 1ª compra, orçamento de WhatsApp, contato humano para alto valor, ordem de ativação, tom. A camada produzir só começa depois dessa aprovação; escreva isso explicitamente no documento.

### 11. Escrever e entregar

Preencha `references/template-estrategia.md` sem pular seção (seção sem dado leva "Não disponível: motivo", como no dossiê), salve como `estrategia-<slug>.md` na pasta atual e mostre no chat o diagnóstico, os objetivos e a ordem de ativação. Dentro do orquestrador, o que o dono lê é a página `plano-<slug>.html` (co-branding loja + Adstart, `skills/adstart-crm/scripts/render_plano.py`); este arquivo é o contrato. Feche com os próximos passos: `adstart-campaign-calendar` (datas e briefs), `adstart-offer-policy` (tetos e cupons, antes de qualquer peça com desconto) e, após aprovação, `adstart-audience-builder`. Se o usuário quiser conferir o tamanho de uma audiência agora, use `preview_audience_customers` via `execute` do MCP da Adstart (ver `../../shared/mcp-fontes.md`) e registre o `total` ao lado do número do dossiê.

## Quando o dossiê é de prontidão (sem pedidos)

Uma conta sem pedidos não tem segmentos, C, afinidade nem sazonalidade. Não invente: a estratégia vira um **plano de prontidão com as primeiras jornadas**. Objetivos passam a ser de integração e captura (pedidos integrados até <data>, SDK com carrinho, % de leads com email), o único segmento é Lead, as jornadas entram quase todas como "bloqueada por <dado>" com a ordem em que destravam, e a de boas-vindas usa o canal que a base realmente tem (se 21 de 23 contatos só têm telefone, é WhatsApp). O esqueleto de uma estratégia assim está em `evals/exemplo-estrategia-prontidao.md`.

## Armadilhas

- Meta sem baseline e número sem origem: o leitor não consegue checar, e a camada produzir vai tratá-lo como verdade. Toda linha numérica cita seção do dossiê ou "informado pelo usuário".
- C padrão ou declarado (`repurchase_cycle_source` = `default` ou `declared`): janelas de 2ª compra e reposição ficam como premissa a confirmar; diga isso nas duas seções.
- Entregabilidade ruim no dossiê (seção 9) coloca limpeza e sunset antes da reativação, mesmo que a reativação valha mais na seção 11.
- Ruptura em produto-herói (seção 8) a menos de 45 dias de uma data ★★★ muda a campanha de calendário dessa data: troque o herói ou mude o ângulo; não planeje em cima de produto sem estoque.
- Base pequena (menos de 30 clientes com 2+ pedidos): metas por segmento viram faixas, e a estratégia prioriza aquisição de dado (captura, SDK) tanto quanto receita.
- Mais de 3 jornadas novas por mês ou mais de 5 objetivos: o time não executa e nada é medido direito.

## Arquivos

- `references/jornadas-always-on.md`: biblioteca das 10 jornadas (gatilho, etapas, timing, canal, saída, oferta por segmento, dependência de dado, KPI, nós do journey-builder).
- `references/priorizacao.md`: método impacto × esforço × dependências de dado, ordem padrão de ativação e capacidade.
- `references/template-estrategia.md`: o template fixo de `estrategia-<slug>.md`.
- `evals/evals.json`: prompts de teste; `evals/exemplo-estrategia-prontidao.md`: esqueleto de uma estratégia em modo prontidão, com uma loja fictícia sem pedidos.
