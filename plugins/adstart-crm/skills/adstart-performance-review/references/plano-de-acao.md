# Do diagnóstico ao plano de ação

O plano é a parte que o usuário vai executar; tudo antes dele existe para justificá-lo. Um bom plano tem poucas ações, cada uma presa a um número, com dono, prazo, valor esperado e uma forma de saber em uma ou duas semanas se funcionou. Um plano ruim é uma lista de boas práticas que serviria para qualquer loja.

## 1. A ordem vem da Teoria das Restrições

Primeiro as ações sobre a **restrição nomeada**, na ordem dos passos; depois, e só depois, ganhos rápidos fora dela.

| Bloco | Pergunta que responde | Prazo típico | Custo |
|---|---|---|---|
| Explorar a restrição | o que tira o máximo do elo fraco sem gastar? | esta semana | zero ou quase |
| Subordinar | o que o resto da operação **para de fazer** para não desperdiçar? | imediato | zero (é parar) |
| Elevar | o que exige investimento para ampliar a restrição? | 2 a 8 semanas | sim |
| Ganhos rápidos fora da restrição | o que é barato, seguro e independente? | 2 semanas | baixo |
| Voltar ao passo 1 | quando e com qual indicador re-diagnosticar? | próximo review | — |

## 2. Catálogo de ações por achado (ponto de partida, não lista para copiar)

Cada linha liga um achado (com o número que o dispara) à ação típica, ao dono e à forma de medir. Adapte à loja; nunca inclua uma ação cujo número de gatilho não apareceu nos dados.

| Achado (gatilho) | Ação típica | Dono | Como medir |
|---|---|---|---|
| Checkout → pedido caiu > 10 pontos vs B, em todos os métodos | reproduzir o checkout no celular e no desktop, conferir erros por etapa (logs, GA4 por dispositivo), reverter a última mudança | dev / CRO | taxa checkout→pedido por dia volta ao patamar de B em 7 dias |
| Aprovação de cartão caiu > 5 pontos | pedir ao gateway os motivos de recusa; ativar retentativa automática; oferecer Pix na tela de recusa; revisar regras do antifraude | financeiro / pagamentos | aprovação de cartão por dia |
| Boleto > 15% do mix ou pagos < 40% | lembrete de boleto em D+1 e D+2 (jornada `orderStatusChanged`), Pix com 3 a 5% de desconto no checkout | CRM (`adstart-journey-builder`) + plataforma | % de boletos pagos; mix de Pix |
| Frete ÷ ticket > 12% ou carrinho → checkout < 40% | revisar tabela de frete; limiar de frete grátis em 1,2 × ticket; mostrar o frete na PDP | logística / plataforma | carrinho→checkout; frete ÷ ticket |
| Produto do top 20 com saldo ≤ 0 | repor com urgência; substituto na PDP; **pausar anúncios do SKU**; avisar quem o viu quando voltar (CRM) | estoque / mídia | dias em ruptura; receita do SKU |
| Feed com > 15% OUT_OF_STOCK ou > 10% inválido | corrigir feed (preço, GTIN, imagem), remover itens mortos | mídia / catálogo | % de itens ativos; impressões do Shopping |
| Sessões pagas caíram e CPM subiu > 30% | trocar criativos nos conjuntos com fadiga (frequência > 3); concentrar verba nas campanhas com ROAS acima do ponto de equilíbrio; revisar públicos | mídia | CPM, CTR, sessões pagas por dia |
| Campanha com ROAS abaixo do ponto de equilíbrio por 14 dias e > 5% do gasto | cortar ou reestruturar; mover a verba | mídia | ROAS da conta; MER |
| ROAS marginal acima do ponto de equilíbrio e conversão estável | aumentar verba em degraus de 20% por semana nas campanhas vencedoras | mídia | MER e receita por dia; parar se o marginal cair |
| Orgânico caiu > 20% sem sazonalidade | conferir indexação, páginas de entrada que perderam, migração/redirects; pedir Search Console | SEO / dev | sessões orgânicas por dia; páginas recuperadas |
| Conversão mobile < 40% da do desktop | revisar checkout mobile (campos, teclado, pagamento em 1 clique) | dev / CRO | conversão por dispositivo |
| Ticket caiu com pedidos estáveis | kits, "compre junto", frete grátis acima de X, cross-sell no carrinho | CRO / merchandising | ticket por dia; itens por pedido |
| Desconto ÷ receita subiu > 3 pontos | revisar cupons ativos e política por segmento | marketing (`adstart-offer-policy`) | desconto ÷ receita |
| Receita de recorrentes caiu; jornadas básicas ausentes | ligar boas-vindas, carrinho abandonado, pós-compra, recompra, reativação | CRM (`adstart-crm-strategy` → `adstart-journey-builder`) | receita do canal Email; % de recompra |
| Bounce > 2% ou reclamação > 0,1% em campanha | pausar, limpar base, sunset | CRM (`adstart-campaign-review`, `adstart-audience-builder`) | bounce por envio |
| Sugestões pendentes de atendimento sobre frete/prazo/troca | criar as bases de conhecimento; levar a resposta para a PDP e o checkout | atendimento (`adstart-knowledge-base-curator`) + CRO | sugestões pendentes; taxa carrinho→checkout |
| GA4, Meta ou Google Ads sem credencial | conectar a integração na Adstart (destrava metade da árvore) | dono / mídia | próximo review com a fonte `ok` |

## 3. Pontuação e corte

Para cada ação, três notas:

- **Impacto** em R$ no próximo período (receita recuperável ou ganho), com a premissa ao lado. Sem como estimar, escreva "não estimado" e justifique a inclusão.
- **Esforço**: baixo (horas, sem terceiros), médio (dias, um time), alto (semanas, investimento).
- **Confiança**: alta (número claro e causa confirmada), média (número claro, causa provável), baixa (hipótese).

Ordem final: bloco da Teoria das Restrições primeiro; dentro do bloco, impacto ÷ esforço, desempatando por confiança. Corte em **10 ações**; as 3 primeiras ganham um parágrafo cada. Se a lista passou de 10, alguma coisa não é prioridade: tire.

## 4. O cartão de cada ação

```
**#N. <Verbo no infinitivo + objeto>** · bloco: <explorar | subordinar | elevar | ganho rápido> · dono: <time ou skill> · prazo: <data>
Por quê: <o número que justifica, com A vs B>.
Impacto: R$ <valor> no próximo período (<premissa>). Esforço: <baixo|médio|alto>. Confiança: <alta|média|baixa>.
Como medir: <indicador>, <quando olhar>, <o que esperar ver>.
```

## 5. "O que não fazer agora"

Três a cinco linhas, cada uma com o motivo em número. É a parte do plano que mais economiza dinheiro. Exemplos de forma: "Não aumentar a verba de Meta até a taxa checkout→pedido voltar a 62% (hoje 48%): cada R$ 1.000 a mais hoje traz R$ 2.100, abaixo do ponto de equilíbrio de R$ 2.500." "Não lançar promoção no produto X: saldo zero desde 12/09."

## 6. Metas do próximo período

Derive da árvore de receita com o cálculo visível, uma linha por nó alterado pelas ações:

```
| Nó | Hoje (A) | Meta | Como chega lá |
| Sessões pagas | 48.200 | 55.000 | criativos novos + verba +20% nas vencedoras (ação 2) |
| Checkout → pedido | 48% | 60% | correção do erro de cartão (ação 1) |
| Receita | R$ 612 mil | R$ 740 mil | 55.000 × 1,45% × R$ 925 (conversão geral sobe de 1,2% para 1,45% com o checkout) |
```

Meta sem cálculo não entra. Se a meta de receita do usuário for maior do que as ações entregam, diga a diferença e o que mais precisaria acontecer.

## 7. Rituais e gatilhos

- **Semanal** (indicadores que avisam antes): sessões por canal, CPM e CTR, taxa carrinho→checkout e checkout→pedido, aprovação por método, saldo dos top 20 produtos, bounce das campanhas. Uma tabela de 8 linhas, 15 minutos.
- **Mensal** (este review): placar, ponte, restrição, plano revisitado, o que funcionou das ações anteriores.
- **Gatilhos de re-diagnóstico** (volta ao passo 1 antes da hora): a métrica da restrição voltou ao patamar; a receita por dia mudou mais de 20% por 3 dias; ruptura em produto do top 10; integração nova conectada.

## 8. Quem executa

| Área | Executa | Observação |
|---|---|---|
| Mídia paga, SEO, CRO, pagamento, frete, estoque | time da loja ou agência, nas plataformas | o MCP da Adstart não executa nada disso; a ação sai com dono e indicador |
| Estratégia e jornadas de CRM | `adstart-crm-strategy` → `adstart-journey-builder` | peças: `adstart-email-template`, `adstart-whatsapp-template`, `adstart-sms-template`, `adstart-push-template`, `adstart-onsite` |
| Audiências | `adstart-audience-builder` | |
| Ofertas e cupons | `adstart-offer-policy` | |
| Atendimento com IA | `adstart-knowledge-base-curator` | |
| Base, RFM, recompra | `adstart-business-360` | quando o dossiê não existe ou está velho |
