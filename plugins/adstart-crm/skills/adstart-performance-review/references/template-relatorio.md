# Template de `performance-<slug>-<periodo>.md`

Nome do arquivo: `performance-<slug>-<periodo>.md`, com `<periodo>` no formato `AAAA-MM` (mês), `AAAA-Www` (semana ISO, ex. `2026-W38`), `AAAA-Qn` (trimestre) ou `AAAA-MM-DD_AAAA-MM-DD` (período livre). Salve na pasta atual; dados e `performance.json` ficam em `adstart-crm-workspace/<slug>/performance-<periodo>/`.

Regras de escrita (valem para o arquivo inteiro):

- Português do Brasil, frases curtas. Termo técnico sempre com a explicação entre parênteses na primeira vez (`references/conceitos.md`, seção 12).
- Cada número tem origem (tabela, fonte ou premissa); número sem origem não entra. Estimativa sempre com a premissa em itálico ao lado.
- R$ com separador de milhar (`R$ 12.345`), percentuais com 1 casa (`12,3%`), datas `dd/mm/aaaa`. Variações com sinal (`−18,2%`, `+R$ 31 mil`).
- Depois de cada tabela, uma ou duas frases de "o que isso significa". Tabela sem leitura é dado, não análise.
- Área sem dado não some: "Não disponível: <motivo>. Para o próximo review: <o que conectar ou enviar>".
- Variações marcadas como ruído aparecem com "(dentro do ruído)" e não geram ação.
- Tamanho alvo: 3 a 6 páginas. O detalhe fica no `performance.json`.

## Template

```markdown
# Performance: <Nome da loja> · <período A por extenso>

Gerado em <dd/mm/aaaa> por adstart-performance-review · business `<id>` · período analisado <dd/mm a dd/mm/aaaa> (A) · comparado com <dd/mm a dd/mm/aaaa> (B)<, e com <mesmo período do ano anterior> (YoY)> · dados até <dd/mm/aaaa>

## 1. Resumo para o dono

5 a 8 frases. O que aconteceu com a receita (valor e variação); de onde veio a variação (uma frase da ponte); qual é a restrição hoje (o elo mais fraco) e quanto ela custa; as 3 ações; a meta do próximo período. Quem lê só isso precisa saber o que fazer amanhã.

## 2. Período, comparação e qualidade dos dados

- Dias em A e em B; sábados e domingos em cada um; datas do calendário varejista ou promoções próprias em A ou B.
- Maturidade: pedidos pendentes dos últimos 2 dias; devoluções ainda a aparecer.
- Mudanças conhecidas (site, verba, preço, estoque, medição) informadas pelo usuário.

| Fonte | Capability | Status | Fonte usada | Cobertura | Observação |
|---|---|---|---|---|---|
| Pedidos | ecommerce_orders | ok / vazio / falhou | nativa / fallback: <qual> / indisponível | A, B, YoY | |
| Itens | ecommerce_order_products | | | |
| GA4 (canais, funil, dispositivo, orgânico) | ga4_data | | | |
| Meta Ads | meta_ads_data | | | |
| Google Ads | google_ads_data | | | |
| Navegação (SDK) | navigation_event_metrics | | | |
| Estoque e feed | list_product_inventory, product_feed_items | | | |
| CRM | list_message_campaigns, message_campaign_metrics | | | |
| Benchmark | benchmark_snapshots | | setor <x> | |
| Atendimento | list_knowledge_base_suggestions | | | |
| Informado pelo usuário | margem, metas, Search Console, PageSpeed... | | | |

## 3. Placar

| Indicador | A | B | Variação | YoY | Leitura |
|---|---|---|---|---|---|
| Receita aprovada | | | | | |
| Pedidos aprovados | | | | | |
| Ticket médio | | | | | |
| Receita por dia | | | | | |
| Sessões (GA4 ou SDK) | | | | | |
| Conversão (pedidos ÷ sessões) | | | | | |
| Aprovação de pagamento | | | | | |
| Gasto de mídia (Meta + Google) | | | | | |
| MER (receita ÷ gasto) | | | | | |
| % de mídia | | | | | |
| CAC de novos | | | | | |
| Novos vs recorrentes (receita) | | | | | |
| Cancelados / devolvidos | | | | | |

Duas frases: o que mudou de verdade (fora do ruído) e o que é efeito de calendário.

## 4. Ponte de receita: de onde veio a variação

Árvore usada: <Sessões × Conversão × Ticket | Pedidos × Ticket>.

| Fator | B | A | Contribuição (R$) |
|---|---|---|---|
| Sessões | | | |
| Conversão | | | |
| Ticket médio | | | |
| **Total** | | | **ΔReceita** |

Uma frase em linguagem simples que repete a tabela. Se um fator sobe e outro cai, explique o que isso costuma significar (mix, tráfego menos qualificado, etc.).

## 5. A restrição: o elo mais fraco hoje

**<Nome da restrição>**: <uma frase do que é>. Receita recuperável estimada: **R$ <x>** no próximo período *(premissa: <volta ao patamar de B | p50 do setor>)*.

Evidência (os três testes): o momento bate (<dia a dia>); outros sinais concordam (<quais>); é a alavanca com maior receita recuperável (<ranking resumido: 1º ..., 2º ..., 3º ...>).

Próximas da fila: <segunda e terceira restrições, com o valor>.

## 6. Diagnóstico por área

Para cada área: tabela curta A vs B (e benchmark ou limiar com a fonte), "o que isso significa" em 1 ou 2 frases, "o que fazer" apontando para o número da ação no plano. Ordem fixa:

### 6.1 Mídia paga (Meta, Google e outras)
Gasto, impressões, cliques, CTR, CPC, CPM, compras e receita atribuída, ROAS por plataforma e por campanha (top 5 por gasto), MER, % de mídia, CAC; posição no benchmark; ROAS marginal (semanas ou campanhas com verba diferente); concentração de gasto; ponto de equilíbrio com a margem. Plataforma que entrou por fallback (GA4 por origem/mídia): tabela própria rotulada "(fallback: GA4)", com sessões, pedidos, receita e custo quando houver, seguida da frase de `references/fallbacks.md` sobre o que se perde e o que a conexão traz. TikTok, Pinterest e outras mídias vistas no GA4 entram aqui com a mesma regra.

### 6.2 Tráfego e SEO
Sessões e receita por canal (GA4) A vs B; orgânico: sessões, conversão, páginas de entrada que mais perderam ou ganharam; direto e email; sem GA4, o que o SDK viu por `utm_source` e a limitação.

### 6.3 Conversão e experiência (CRO)
Funil por etapa A vs B com a receita recuperável de cada etapa; dispositivo; páginas com visita e sem carrinho (SDK por URL); objeções do atendimento que afetam a conversão.

### 6.4 Pagamento
Mix por método; aprovação por método; pendentes e cancelados; parcelamento; receita perdida por recusa ou boleto não pago *(premissa)*.

### 6.5 Frete e logística
Frete ÷ ticket; % com frete grátis; estados e o custo; o que o carrinho vê.

### 6.6 Ticket e mix
Ticket, itens por pedido, preço médio, desconto ÷ receita; produtos que mais subiram e caíram em receita (top 5 cada); novos vs recorrentes; site vs marketplace.

### 6.7 Produtos e estoque
Ruptura com demanda (SKU, dias sem saldo, receita perdida estimada); parados; saúde do feed; concentração do top 10.

### 6.8 CRM e base
Receita do canal Email/CRM A vs B; campanhas ativas e jornadas básicas ausentes; alertas de bounce e reclamação; o que o dossiê diz da base (se existir).

### 6.9 Atendimento
Sugestões pendentes por tema; o que elas dizem sobre frete, prazo, troca, pagamento; nota de qualidade das bases.

## 7. Plano de ação

| # | Ação | Bloco | Dono | Prazo | Impacto (R$) | Esforço | Confiança | Como medir |
|---|---|---|---|---|---|---|---|---|
| 0 | Conectar <integração> na Adstart (só quando a restrição ou metade da árvore depende dela) | pré-requisito | quem tem acesso à conta | | o que destrava | baixo | alta | fonte `ok` no próximo review |
| 1 | | explorar | | | | | | |
| ... | | | | | | | | |

Depois da tabela, um cartão (`references/plano-de-acao.md`, seção 4) para cada uma das 3 primeiras ações.

### O que não fazer agora
- <ação tentadora> porque <número>.

## 8. Metas do próximo período

| Nó da árvore | Hoje (A) | Meta | Como chega lá |
|---|---|---|---|

Se o usuário tem meta própria, compare: a diferença entre a meta dele e o que o plano entrega, e o que mais seria necessário.

## 9. Rituais e alertas

Tabela semanal (8 indicadores que avisam antes, com o valor de hoje e o limite que dispara ação); data do próximo review; gatilhos de re-diagnóstico.

## 10. Fontes, premissas e o que não deu para medir

- Premissas usadas (margem, família de status, fuso, janela de atribuição, receita recuperável, cliente novo).
- `requestId` de cada exportação, hora da listagem de campanhas, pasta dos dados, versão do script.
- O que entrou por fallback e o que conectar, em ordem de impacto, cada item com o que a conexão nativa traz (copie a tabela "Fontes usadas por fallback e o que conectar" do `performance.md` e escreva a frase de `references/fallbacks.md`); depois o que não deu para medir de jeito nenhum (PageSpeed, margem, custo de frete, `categories.csv`).
```

## Checklist antes de entregar

Rode `python3 scripts/check_report.py performance-<slug>-<periodo>.md` e confira à mão o que o script não vê:

1. O resumo tem 5 a 8 frases e responde: o que aconteceu, por quê, qual é a restrição, as 3 ações, a meta.
2. Todo termo técnico tem explicação simples na primeira vez (seção 12 de `conceitos.md`), inclusive em tabelas e títulos de linha, e inclusive os que parecem óbvios para quem é do ramo: checkout (a etapa de pagamento), conversão (de cada 100 visitas, quantas viram pedido), sessões (visitas).
3. O mesmo número tem o mesmo valor em todo o relatório; premissa diferente, explicação ao lado.
4. Nenhum cenário com data já passada ("se corrigir até o dia X") quando X é anterior à data do relatório.
5. A restrição nomeada é uma só; as demais estão em "próximas da fila".
6. Toda ação tem dono, prazo, impacto em R$ (ou "não estimado" com motivo), esforço, confiança e como medir; nenhum prazo é anterior à data do relatório.
6b. A receita recuperável da restrição é a maior alavanca da área, não a soma de alavancas que se sobrepõem; o mesmo valor aparece no resumo, na seção 5 e no plano.
7. "O que não fazer agora" tem número ao lado de cada item.
8. Metas com cálculo visível; fontes com `requestId` e premissas listadas; nada do MCP foi executado além de leitura.
9. Toda fonte que entrou por fallback está rotulada nas tabelas e tem, na seção 10, o que foi usado, o que se perde e o que a conexão traz; a ação 0 existe quando a restrição ou a mídia dependem dela.
