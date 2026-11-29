# Promessas da loja e prova social

Uma promessa na peça ("frete grátis acima de R$ 199", "troca em 30 dias") é uma oferta no sentido do Código de Defesa do Consumidor: vincula a loja. Uma prova social ("4,8 estrelas em 1.230 avaliações") é verificável e, se for inventada, derruba a confiança que ela deveria construir. Por isso as duas só entram com origem rastreável, e esta referência diz como achar, validar e escrever cada uma.

## Padrões para extrair promessas

Aplique sobre `name`, `content`, `mainRules`, `exceptions` e `expectedResponseExample` das bases de **atendimento** (texto em minúsculas, sem acento), sobre a FAQ e sobre o que o usuário escreveu. Os três primeiros são os mesmos do script do dossiê.

| Promessa | Padrão (regex, texto sem acento) | Exemplo capturado |
|---|---|---|
| Frete grátis acima de | `frete\s+gratis[^.\n]{0,60}?r\$\s?(\d+[.,]?\d*)` | "frete grátis para compras acima de R$ 199" |
| Frete grátis por região | `frete\s+gratis[^.\n]{0,60}?(sul|sudeste|nordeste|norte|centro-oeste|sp|rj|mg|capital)` | "frete grátis para SP capital" |
| Parcelamento sem juros | `(\d{1,2})\s?x\s+sem\s+juros` | "10x sem juros" |
| Desconto no Pix | `(\d{1,2})\s?%[^.\n]{0,20}?(no\s+)?pix` | "5% de desconto no Pix" |
| Prazo de troca | `(\d{1,3})\s+dias\s+(?:corridos\s+)?(?:para|de)\s+(?:troca\|devolu)` e `troca[^.\n]{0,40}?(\d{1,3})\s+dias` | "30 dias para troca" |
| Prazo de entrega | `(?:entrega|prazo)[^.\n]{0,40}?(\d{1,2})\s*(?:a\s*(\d{1,2})\s*)?dias?\s+uteis` | "entrega em 3 a 7 dias úteis" |
| Prazo de postagem | `post(?:agem|ado)[^.\n]{0,30}?(\d{1,2})\s*dias?\s+ut` | "postado em até 2 dias úteis" |
| Garantia | `garantia[^.\n]{0,30}?(\d{1,3})\s*(dias|meses|anos?)` | "garantia de 12 meses" |
| Cupom de 1ª compra | `(primeira\s+compra|1a\s+compra)[^.\n]{0,40}?(\d{1,2})\s?%` e `cupom\s+([a-z0-9]{3,20})` | "10% na primeira compra com BEMVINDO" |
| Cashback | `(\d{1,2})\s?%[^.\n]{0,20}?cashback` | "5% de cashback" |
| Horário de atendimento | `(?:atendimento|horario)[^.\n]{0,40}?(\d{1,2})h?\s*(?:as|a|-)\s*(\d{1,2})h` | "segunda a sexta, 9h às 18h" |
| Loja física / retirada | `(retira(?:da)?|loja\s+fisica)[^.\n]{0,60}` | "retirada em loja em 24h" |

## Validar antes de aceitar

1. **Origem de atendimento.** Veio de base interna, plano, contrato comercial ou "proposta"? Não é promessa. Exemplo: "BEMVINDO: primeira compra, frete grátis + 5% cashback" vinha com "É proposta do plano, não regra vigente" na mesma frase; o regex captura, o leitor descarta. Leia a frase inteira e o `purpose` da base.
2. **Sem conflito.** Duas bases com valores diferentes para a mesma promessa (30 e 7 dias de troca) → nenhuma entra até o usuário dizer qual vale; registre o conflito como pendência e como entrada para a curadoria.
3. **Sanidade numérica.** Frete grátis acima de R$ 1 ou parcelamento em 48x são erro de extração; descarte e leia à mão.
4. **Vigência.** Promoção com data ("até 30/06") só vale se a data é futura; senão vira "já praticou X em <data>", que é histórico, não promessa.
5. **Consistência com o dossiê.** Frete grátis acima de R$ 199 numa loja de ticket médio R$ 90 é promessa que quase ninguém alcança: registre e sugira à skill de oferta o teto `ticket médio × 1,2` da política.

Saída: tabela `promessa · valor · origem (base id/nome, site ou usuário) · frase original · status (confirmada | conflito | não encontrada)`. "Não encontrada" é linha obrigatória para frete, troca e parcelamento, porque são as três que toda peça quer afirmar; sem elas, o brief diz "não prometer".

## Prova social utilizável

O que conta como prova (em ordem de força), de onde vem e como escrever:

| Prova | Fonte real | Forma na peça |
|---|---|---|
| Nota e volume de avaliações | exportação de avaliações do usuário (contar e calcular média); selo da plataforma | "4,8 de 5 em 1.230 avaliações" |
| Avaliação citada | avaliação 5 estrelas da exportação, anonimizada | "Chegou antes do prazo e o tamanho veio certinho" (cliente de SP, out/2026) |
| Mais vendido | `categories.top_products_by_orders` do dossiê | "o mais pedido da loja nos últimos 12 meses" |
| Recompra | `cohorts.overall_repurchase` do dossiê | "3 em cada 10 clientes compram de novo em 90 dias" (só se ≥ 25%) |
| Quem levou A também levou B | `affinity.pairs` (confiança, pedidos juntos ≥ 10) | "quem leva a ração premium costuma levar o petisco" |
| Tempo de mercado, CNPJ, loja física | site, base institucional, usuário | "desde 2015, loja em Blumenau" |
| Promessa cumprida | promessas confirmadas | "troca grátis em 30 dias" |
| Nota no Reclame Aqui | usuário ou página pública que ele indicar | "nota 8,7 no Reclame Aqui" |

Regras de escrita:

- Número redondo só quando for arredondamento declarado do dado real ("mais de 1.200 avaliações" para 1.230). "Milhares de clientes satisfeitos" sem contagem não entra.
- Sem superlativo sem fonte ("o melhor", "o mais amado"); "mais vendido" exige o ranking do dossiê e a janela.
- Citação de avaliação: até 20 palavras, sem nome, sem cidade pequena identificável, sem dados do pedido; cite estado e mês.
- Prova social de um produto só vale para a peça daquele produto; não transfira a nota de um item para a loja inteira.
- Toda frase sai com a fonte entre parênteses no arquivo (a peça omite a fonte, o brief guarda).
- O que depende de dado que não veio fica como `<nº de avaliações>` e vai para as pendências; a skill de peça não preenche placeholder por conta própria.
