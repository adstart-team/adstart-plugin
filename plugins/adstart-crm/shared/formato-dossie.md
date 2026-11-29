# Formato do dossiê da loja

O dossiê é o contrato entre as skills: `adstart-business-360` escreve, as demais leem. Nome do arquivo: `dossie-<slug>.md` na pasta de trabalho atual, onde `<slug>` é o nome do business em minúsculas, sem acentos, com hífens (`casa-verde`). A loja e o slug vêm do registro `adstart-lojas.md` (`lojas.md`); há um dossiê por loja. Os dados brutos e o `analysis.json` ficam em `adstart-crm-workspace/<slug>/`.

Regras de escrita:

- **Cada número tem origem**: ao lado ou na seção "Fontes e premissas". Número sem origem não entra.
- **Seções sem dado não somem**: ficam com a frase "Não disponível: <motivo>", porque a ausência também orienta (por exemplo, sem GA4 não dá para atribuir receita a canal).
- **Premissas explícitas**: toda estimativa (receita potencial, ciclo de recompra padrão, categoria inferida) aparece com a premissa em itálico ao lado.
- **Português do Brasil**, R$ com separador de milhar (`R$ 12.345,67`), percentuais com 1 casa (`12,3%`), datas `dd/mm/aaaa`.
- Tamanho alvo: 2 a 5 páginas. O detalhe fica no `analysis.json`.

## Template

```markdown
# Dossiê 360: <Nome da loja>

origem: **calculado** por adstart-business-360 em <dd/mm/aaaa> (ou **declarado** por <quem> em <dd/mm/aaaa> via adstart-crm-import; ou os dois, com as duas datas) · business `<id>` · site <url> · período analisado <dd/mm/aaaa> a <dd/mm/aaaa> · data de referência <dd/mm/aaaa>

## 1. Resumo executivo

5 a 8 frases: tamanho da operação, saúde da base (quanto da receita vem de recompra), os 3 maiores vazamentos e as 3 maiores oportunidades com o valor estimado. Quem ler só isso precisa saber o que fazer primeiro.

## 2. Fontes disponíveis

| Fonte | Capability | Status | Linhas / período | Observação |
|---|---|---|---|---|
| Pedidos | ecommerce_orders | ok / vazio / erro | | |
| Itens de pedido | ecommerce_order_products | | | |
| Clientes | customers | | | |
| Feed de produtos | product_feed_items | | | |
| Estoque | list_product_inventory | | | |
| Navegação | navigation_event_metrics | | | |
| GA4 | ga4_data | | | |
| Campanhas | list_message_campaigns + message_campaign_metrics | | | |
| Audiências e tags | list_audiences, list_customer_tags | | | |
| Bases de conhecimento | list_knowledge_bases, get_knowledge_base_quality | | | |
| Conversas de atendimento | (não existe no MCP) | indisponível | | |

## 3. Operação em números

**Vertical / categoria principal da loja** (campo fixo: ex. "moda feminina", "pet", "suplementos"; da seção 6, do site ou do usuário): decide a coluna "quem vende mais" do calendário e os modelos de peça. **Tipo de operação** (reposição, sazonal, durável ou de ticket alto, B2B, assinatura, catálogo curto, sem entrega física; um ou mais, com o dado que sustenta; `tipos-de-operacao.md`): decide quais jornadas valem a pena e o ciclo usado quando C não é observável.

Pedidos aprovados, receita, ticket médio, itens por pedido, frete médio, clientes compradores, pedidos por cliente, % de clientes com 2+ pedidos, % da receita vinda de recompra, mix de pagamento (Pix/cartão/boleto), parcelamento médio, origem (site/marketplace), top 5 estados. Comparar últimos 90 dias com os 90 anteriores quando houver histórico.

## 4. Base de clientes: RFM e segmentos

Ciclo de recompra C (observado ou padrão). Tabela por segmento: clientes, % da base, receita, % da receita, ticket médio, recência média, frequência média. Destaques: `high_value_at_risk` (quantos, quanto valem), Leads sem compra. Divergência com o RFM nativo da Adstart, se consultado.

**Segmentos do usuário** (só quando a loja já tem segmentação própria; escrita por adstart-crm-import e mantida pelas demais): tabela com o nome do usuário, a regra como ele define, o tamanho declarado e o calculado (quando houver), como montar na Adstart (filtro do catálogo) e o segmento do plugin mais próximo. Quando esta tabela existe, todas as skills usam os nomes do usuário (regras em `shared/rfm-e-segmentos.md`, seção "Segmentos do usuário"), e a tabela por segmento acima sai com os cortes dele quando `adstart-crm-workspace/<slug>/segment-rules.json` existir (coluna "Segmento" com "VIP (Campeão)").

**Cobertura de canal** (quando disponível): % da base com email, com telefone, com opt-in de WhatsApp, com opt-in de push (`customers` traz email e telefone; opt-ins vêm da CDP `standard_customer_object` via `preview_audience_customers`, ou do usuário). É o que decide se WhatsApp pode ser E1 e se push vale a pena.

## 5. Recompra e coortes

Tempo até a 2ª compra (p25, p50, p75). % de cada coorte mensal de 1ª compra que voltou em 30/60/90/180 dias. Tendência (as coortes recentes recompram mais ou menos que as antigas?). Janelas recomendadas para a jornada de 2ª compra.

## 6. Produtos e categorias

Receita por categoria (e como a categoria foi obtida: `categories.csv`, marca ou heurística do nome). Top 10 produtos por receita e por nº de pedidos. Produtos de entrada (mais comuns na 1ª compra) e produtos de recompra. Afinidades: top 10 pares comprados juntos (suporte, confiança, lift) com leitura em uma frase cada.

**Produtos de recompra com ciclo por produto** (quando disponível): para cada produto de recompra, a mediana em dias entre compras do mesmo produto pelo mesmo cliente e a marcação **consumível** (ciclo curto e regular: ração, suplemento, cosmético) ou **durável** (compra única ou ciclo longo). É o que a jornada de reposição usa no lugar do C geral.

## 7. Sazonalidade própria

Índice por mês (receita do mês ÷ média mensal), por dia da semana e por hora. Meses e dias com índice > 1,2 e < 0,8. Cruzamento com `shared/calendario-varejo-br.md`: quais datas do calendário explicam os picos e quais datas fortes do varejo a loja ainda não explora.

## 8. Estoque

SKUs em ruptura com demanda (vendidos nos últimos 90 dias e sem saldo), SKUs parados (saldo e sem venda em 90 dias) com valor a preço de feed quando houver, SKUs com saldo desconhecido. Itens do feed inválidos ou fora de estoque.

## 9. Funil e navegação

Sessões → visualizações de produto → adições ao carrinho → checkout → compra, com taxas e o maior salto. Top URLs. Campanhas de mensagem: entrega, abertura, clique, bounce, reclamação por campanha; alertas (bounce > 2%, complaint > 0,1%).

**Histórico de campanhas por data comercial** (quando disponível): o que a loja fez na última Black Friday, Dia das Mães, Natal etc. (campanhas de `list_message_campaigns` com `firstSentAt` na janela da data, ou informado pelo usuário) e o resultado (enviados, clique, pedidos atribuídos). **Receita por email enviado** (quando houver pedidos atribuíveis: receita atribuída ÷ enviados, com a janela de atribuição ao lado): é a linha de base que o calendário usa para testar datas novas e o review usa para comparar.

## 10. Voz do cliente e atendimento

Temas das bases de conhecimento por frequência (escolha do produto: tamanho, medida ou compatibilidade; troca, frete/prazo, pagamento, rastreio/atraso, cancelamento/reembolso, qualidade, confiança, promoção/cupom), nota de qualidade por tema, promessas da loja encontradas (frete grátis acima de X, parcelamento, prazo de troca). O que isso implica para as peças (objeções a responder no email) e para o produto (tamanho recorrente = guia de medidas).

## 11. Oportunidades ranqueadas

Tabela: # · oportunidade · segmento/alvo · tamanho (clientes ou pedidos) · receita potencial (R$) · premissas · esforço (baixo/médio/alto) · skill que executa. Ordenada por receita potencial. Depois da tabela, 1 parágrafo por oportunidade do top 5 explicando o raciocínio e o primeiro passo.

## 12. Fontes e premissas

Lista de tudo que foi assumido (C padrão, taxas de conversão usadas nas estimativas, categorização, período), ids das exportações (`requestId`), pasta dos CSVs, versão do script e data.

## 13. CDP: dados além do pedido

Inventário dos objetos da CDP (`list_custom_objects`, schema, `totalRecords`, preenchimento numa amostra; código em `skills/adstart-cdp-model/references/inventario.md`, sem dado pessoal): objeto · tipo (operacional, perfil, entidade, teste) · registros · campos com preenchimento % · relacionamentos · fonte de audiência? · quem alimenta · última atualização. O que já dá para usar hoje (campo com preenchimento > 30%: audiência, variável, supressão). **Lacunas para a vertical** (`shared/cdp-por-vertical.md`): os 3 campos ★ que a loja não tem e o que cada um destravaria (reposição por consumo, troca de fase, data pessoal, compatibilidade), com a oportunidade correspondente na seção 11 apontando para `adstart-cdp-model`. Campos sensíveis existentes marcados "confirmar base legal e finalidade".
```

## Dossiê declarado

Nem toda loja começa pelo raio-x. Quem já opera CRM e conhece a operação pode começar por um **dossiê declarado**: o mesmo arquivo, as mesmas 12 seções, escrito por `adstart-crm-import` a partir do que o usuário sabe e do material que ele trouxe, sem exportar pedidos. Regras:

- O cabeçalho diz `origem: declarado por <quem> em dd/mm/aaaa`. Cada valor declarado leva "(declarado)"; cada dedução leva "(inferido)"; o que o usuário não sabe fica "Não disponível: não declarado; `adstart-business-360` calcula" (nunca um número inventado para completar a seção).
- **Campos mínimos** para a camada decidir funcionar (as 10 perguntas de `skills/adstart-crm-import/references/dossie-declarado.md`): vertical e categorias (3, 6); pedidos/mês, ticket e receita (3); % de recompra (3, 4); ciclo de recompra e produtos de reposição (4, 5, 6); segmentação própria ou "nenhuma" (4); cobertura de canal (4); datas fortes e meses fracos (7); estoque parado, ruptura e estado do feed (8); jornadas que já rodam e linha de base externa (9); reclamações e promessas (10). O que faltar vira premissa declarada na seção 12 e pergunta do portão 1 ou 2.
- **Seção 11 sem valor em R$**: as oportunidades aparecem na ordem do usuário (ou na ordem padrão do plugin: always-on antes de calendário) com "receita potencial: a estimar"; estimativa só com dado calculado ou com número que o usuário declarou e premissa ao lado.
- **Métrica de outra ferramenta** entra na seção 9 como "linha de base externa", sempre com ferramenta, período e base (nº de campanhas ou envios) e janela de atribuição quando houver; nunca como resultado da Adstart.
- **Completar, não substituir**: quando `adstart-business-360` roda sobre um dossiê declarado, os números calculados entram, as declarações ficam onde não houver dado (vertical, promessas, datas citadas), a tabela "Segmentos do usuário" fica e ganha "Tamanho calculado", o cabeçalho passa a `origem: declarado em dd/mm, calculado em dd/mm` e a seção 12 lista cada divergência relevante ("C declarado 45 dias, observado 71").
- **O que o declarado nunca tem** e o orquestrador diz ao usuário em uma linha: coortes de recompra, afinidades (comprados juntos), sazonalidade por hora, ruptura por SKU e divergência com o RFM nativo. É o que mais muda um plano de 2ª compra e de cross-sell, e só a exportação mostra.

## Como as outras skills leem o dossiê

- `adstart-crm-strategy` usa as seções 1, 3, 4, 5, 7, 8, 9, 10 e 11 (cobertura de canal da seção 4 decide o mix de canal).
- `adstart-campaign-calendar` usa 3 (vertical), 6, 7, 8, 9 (histórico por data comercial e receita por email enviado) e 11.
- `adstart-offer-policy` usa 3, 4, 6, 8 e 10.
- `adstart-audience-explorer` usa 4, 5 e 11; `adstart-audience-builder` usa 4 e 11 (e refaz as contagens com `preview_audience_customers`).
- `adstart-catalog-intel` usa 6 (inclusive ciclo por produto e consumível/durável) e 8; `adstart-voice-of-customer` reescreve a 10.
- As skills de peça (`adstart-email-template`, `adstart-whatsapp-template`, `adstart-sms-template`, `adstart-push-template`, `adstart-onsite`) usam 6 (produtos-herói e afinidades) e 10 (objeções a responder); `adstart-journey-builder` usa 5 (janelas da jornada) e 9 (canal com melhor engajamento).
- `adstart-campaign-review` usa 9 como linha de base.
- `adstart-cx-review` usa 3 (pedidos aprovados, para a taxa de contato), 9 (jornadas ativas) e 10, e realimenta a 10 com os motivos de contato medidos.
- `adstart-cdp-model` usa 3 (vertical), 6 (produtos de recompra) e 13 (inventário e lacunas da CDP) e escreve `cdp-<slug>.md`; `adstart-crm-strategy` lê a 13 para a seção "Dados a coletar"; `adstart-audience-explorer` e `adstart-audience-builder` leem a 13 para saber quais campos da CDP já sustentam audiência.

Se uma skill precisar de um dado que o dossiê não tem, ela pede ao usuário para rodar `adstart-business-360` de novo em vez de recalcular por fora: o dossiê é a única fonte de verdade da sessão. Num dossiê declarado, a skill segue com a premissa declarada e diz, em uma linha, o que o cálculo acrescentaria; não para.
